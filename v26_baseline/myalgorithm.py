import time
import os
import baseline_greedy

def _build_operations(assignments: list[dict]) -> dict:
    buckets = {}
    for a in assignments:
        t_entry = int(a["entry_time"])
        t_exit  = int(a["exit_time"])
        bid     = a["block_id"]
        bay     = a["bay_id"]
        buckets.setdefault(t_exit,  []).append((0, "EXIT",  bid, bay, None,    None,    None))
        buckets.setdefault(t_entry, []).append((1, "ENTRY", bid, bay, a["x"], a["y"], a["orient_idx"]))

    operations = {}
    for t in sorted(buckets):
        ops = sorted(buckets[t], key=lambda x: (x[0], x[2]))
        result = []
        for _, kind, bid, bay, x, y, orient_idx in ops:
            op = {"type": kind, "block_id": bid, "bay_id": bay}
            if kind == "ENTRY":
                op["x"] = x
                op["y"] = y
                op["orient_idx"] = orient_idx
            result.append(op)
        operations[str(t)] = result
    return operations

# ============================================================================
# Island Model: top-level worker function (must be picklable for spawn)
# ============================================================================
def _alns_island_worker(prob_info, alns_config, time_limit, initial_sequence, seed):
    """
    Runs a complete ALNS optimization in an independent OS process.
    No shared state with other workers. Returns (score, operations_dict) or None.
    """
    import random
    random.seed(seed)
    
    from alns_optimizer import ALNSOptimizer
    from sequence_packer import SequencePacker
    from geometry_oracle import ShapeCacher
    
    try:
        optimizer = ALNSOptimizer(prob_info, **alns_config)
        best_score, best_assigns = optimizer.optimize(
            time_limit=time_limit,
            initial_sequence=initial_sequence
        )
        
        if best_assigns is not None:
            ops = _build_operations(best_assigns)
            return {"score": best_score, "operations": ops}
    except Exception as e:
        print(f"[ISLAND worker seed={seed}] Exception: {e}", flush=True)
    
    return None

def algorithm(prob_info, timelimit=30):
    """Main entry point — ALNS Pipeline Wrapper with Macro Fusion."""
    original_n_blocks = len(prob_info['blocks'])
    is_behemoth_origin = original_n_blocks > 250
    if is_behemoth_origin:
        import macro_fusion
        import utils
        t_fusion_start = time.time()
        print(f"[MACRO FUSION] Fusing Behemoth instance: {original_n_blocks} blocks", flush=True)
        try:
            macro_prob, fusion_map = macro_fusion.fuse_blocks(prob_info, target_n=150)
            n_macro = len(macro_prob['blocks'])
            fusion_time = time.time() - t_fusion_start
            print(f"[MACRO FUSION] Fusion complete: {n_macro} macro-blocks ({fusion_time:.1f}s)", flush=True)
            
            # Pass reduced timelimit to account for fusion time + unpack overhead
            macro_timelimit = timelimit - fusion_time - 3.0  # 3s for unpack + feasibility
            macro_sol = _run_algorithm_core(macro_prob, macro_timelimit, is_behemoth_origin=is_behemoth_origin, original_n_blocks=original_n_blocks)
            
            if macro_sol and "operations" in macro_sol:
                # Skip macro feasibility check — just unpack and validate on original
                print("[MACRO FUSION] Unpacking Macro Solution...", flush=True)
                unpacked_sol = macro_fusion.unpack_blocks(macro_sol, fusion_map)
                feas_unpacked = utils.check_feasibility(prob_info, unpacked_sol)
                if feas_unpacked.get("feasible", False):
                    print("[MACRO FUSION] SUCCESS: Unpacked solution is feasible.", flush=True)
                    return unpacked_sol
                else:
                    print(f"[MACRO FUSION] Unpacked solution infeasible.", flush=True)
        except Exception as e:
            print(f"[MACRO FUSION] Exception during fusion pipeline: {e}", flush=True)
            
        print("[MACRO FUSION] Fallback to original problem.", flush=True)
        
    return _run_algorithm_core(prob_info, timelimit, is_behemoth_origin=is_behemoth_origin, original_n_blocks=original_n_blocks)

def _solution_to_sequence(operations_dict):
    """Convert operations dict to sequence of (block_id, bay_id, orient_idx) sorted by entry_time."""
    entries = []
    for t_str, ops in operations_dict["operations"].items():
        t = int(t_str)
        for op in ops:
            if op["type"] == "ENTRY":
                entries.append((t, op["block_id"], op["bay_id"], op["orient_idx"]))
    
    entries.sort(key=lambda x: x[0])
    return [(e[1], e[2], e[3]) for e in entries]

def _generate_edd_sequence(prob_info):
    """Generate a naive EDD (Earliest Due Date) initial sequence."""
    import math
    blocks = prob_info["blocks"]
    bays = prob_info["bays"]
    n_bays = len(bays)
    
    blocks_with_id = [(i, b) for i, b in enumerate(blocks)]
    blocks_sorted = sorted(blocks_with_id, key=lambda x: x[1]["due_date"])
    
    seq = []
    for bi, b in blocks_sorted:
        prefs = b.get("bay_preferences", [0] * n_bays)
        bays_ordered = sorted(range(n_bays), key=lambda x: prefs[x], reverse=True)
        chosen_bay = bays_ordered[0]
        chosen_orient = 0
        for bay_id in bays_ordered:
            for oi in range(len(b["shape"])):
                orient = b["shape"][oi]
                layers = orient["layers"]
                ref_x, ref_y = layers[0][0]
                xs = [v[0] - ref_x for l in layers for v in l]
                ys = [v[1] - ref_y for l in layers for v in l]
                eff_w = math.ceil(-min(xs)) + max(xs)
                eff_h = math.ceil(-min(ys)) + max(ys)
                if eff_w <= bays[bay_id]["width"] + 1e-6 and eff_h <= bays[bay_id]["height"] + 1e-6:
                    chosen_bay = bay_id
                    chosen_orient = oi
                    break
            else:
                continue
            break
        seq.append((bi, chosen_bay, chosen_orient))
    return seq

def _run_algorithm_core(prob_info, timelimit=30, is_behemoth_origin=False, original_n_blocks=None):
    """Core ALNS Pipeline Wrapper."""
    # --- MOVE 2a: n_blocks-based dispatch ---
    current_n_blocks = len(prob_info['blocks'])
    if original_n_blocks is None:
        original_n_blocks = current_n_blocks

    if current_n_blocks <= 150 and not is_behemoth_origin:
        dispatch_tier = "LEGACY_TIER_A"
        alns_config = {
            "use_legacy_selection": True,
            "use_legacy_repair_override": True,
        }
    else:
        dispatch_tier = "BANDIT_DESTROY_ONLY_TIER_B"
        alns_config = {
            "use_legacy_selection": False,       # UCB1 destroy ON
            "use_legacy_repair_override": True,  # UCB1 repair HARD-GATED (legacy repair path)
        }

    print(f"[V22a DISPATCH] original_n_blocks={original_n_blocks} fused_n_blocks={current_n_blocks} is_behemoth_origin={is_behemoth_origin} dispatch_tier={dispatch_tier} "
          f"use_legacy_selection={alns_config['use_legacy_selection']} "
          f"use_legacy_repair_override={alns_config['use_legacy_repair_override']}",
          flush=True)
    # --- END MOVE 2a dispatch ---

    try:
        return _alns_pipeline(prob_info, timelimit, alns_config)
    except Exception as e:
        print(f"[ALNS_WRAPPER] Exception: {e}")
        return baseline_greedy.greedyalgorithm(prob_info, timelimit)

def _alns_pipeline(prob_info, timelimit, alns_config):
    t_start = time.time()
    n_blocks = len(prob_info["blocks"])
    
    # Behemoth Bypass removed: macro_fusion now handles scaling.
    
    # Scale Hybrid budget: larger problems need more initial time
    if n_blocks <= 150:
        hybrid_budget_frac = 0.25
    elif n_blocks <= 250:
        hybrid_budget_frac = 0.35
    else:
        hybrid_budget_frac = 0.45  # Move 3b: cap at 45% to leave runway for ALNS on behemoths
        
    hybrid_time = max(15.0, timelimit * hybrid_budget_frac)
    
    # 1. Generate Safe Incumbent using Hybrid Engine
    print(f"[ALNS_WRAPPER] Hybrid phase for {n_blocks} blocks (limit: {hybrid_time:.1f}s)")
    import hybrid_engine
    safe_incumbent = hybrid_engine.algorithm(prob_info, timelimit=hybrid_time)
    
    time_spent = time.time() - t_start
    safety_buffer = 5.0
    remaining = timelimit - time_spent - safety_buffer
    
    # 2. Skip ALNS if insufficient time
    if remaining < 10.0:
        print(f"[ALNS_WRAPPER] Returning Hybrid safe incumbent (remaining={remaining:.1f}s, blocks={n_blocks}).")
        return safe_incumbent
    
    # 3. Extract initial sequence from Hybrid solution
    initial_seq = _solution_to_sequence(safe_incumbent)
    
    # 4. Island Model Parallel ALNS (if enough time)
    if remaining > 15.0 and n_blocks > 100:
        print(f"[ISLAND MODEL] Launching parallel ALNS (remaining={remaining:.1f}s, blocks={n_blocks})")
        island_result = _run_island_model(prob_info, alns_config, remaining, initial_seq)
        if island_result is not None:
            return island_result
        # Fall through to single-threaded ALNS if island failed
        print("[ISLAND MODEL] Island model failed, falling back to single ALNS.")
        # Recalculate remaining time after island attempt
        time_spent = time.time() - t_start
        remaining = timelimit - time_spent - safety_buffer
        if remaining < 5.0:
            return safe_incumbent
    
    # 5. Single-threaded ALNS fallback
    print(f"[ALNS_WRAPPER] ALNS Optimization Phase for {n_blocks} blocks (limit: {remaining:.1f}s)")
    from alns_optimizer import ALNSOptimizer
    optimizer = ALNSOptimizer(prob_info, **alns_config)
    best_score, best_assigns = optimizer.optimize(time_limit=remaining, initial_sequence=initial_seq)
    
    if best_assigns is not None:
        alns_sol = {"operations": _build_operations(best_assigns)}
        from utils import check_feasibility
        feas_result = check_feasibility(prob_info, alns_sol)
        if feas_result["feasible"]:
            print(f"[ALNS_WRAPPER] ALNS completed successfully and is FEASIBLE.")
            return alns_sol
        else:
            print(f"[ALNS_WRAPPER] ALNS returned INFEASIBLE schedule (Stage {feas_result.get('stage')}). Falling back to Hybrid.")
        
    print(f"[ALNS_WRAPPER] Returning Hybrid safe incumbent.")
    return safe_incumbent

def _run_island_model(prob_info, alns_config, remaining, initial_seq):
    """
    Spawn up to 4 independent ALNS workers with different random seeds.
    Workers 0,1 use the Hybrid initial sequence.
    Workers 2,3 use a naive EDD sequence for diversity.
    Returns the best feasible solution or None.
    """
    from concurrent.futures import ProcessPoolExecutor, as_completed
    
    max_workers = min(4, os.cpu_count() or 4)
    # Reserve 8s for process spawn overhead (Windows spawn is slow) + result collection
    worker_time = remaining - 8.0
    
    if worker_time < 8.0:
        return None
    
    # Diversity split: Workers 0,1 get Hybrid seq, Workers 2,3 get EDD seq
    edd_seq = _generate_edd_sequence(prob_info)
    
    worker_configs = [
        (initial_seq, 42),
        (initial_seq, 137),
        (edd_seq, 256),
        (edd_seq, 999),
    ][:max_workers]
    
    print(f"[ISLAND MODEL] Spawning {len(worker_configs)} workers (time={worker_time:.1f}s each)", flush=True)
    
    results = []
    try:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            futures = {}
            for seq, seed in worker_configs:
                f = pool.submit(
                    _alns_island_worker,
                    prob_info, alns_config, worker_time, seq, seed
                )
                futures[f] = seed
            
            for f in as_completed(futures, timeout=worker_time + 3.0):
                seed = futures[f]
                try:
                    r = f.result(timeout=1.0)
                    if r is not None:
                        print(f"[ISLAND MODEL] Worker seed={seed} returned score={r['score']:.0f}", flush=True)
                        results.append(r)
                    else:
                        print(f"[ISLAND MODEL] Worker seed={seed} returned None", flush=True)
                except Exception as e:
                    print(f"[ISLAND MODEL] Worker seed={seed} exception: {e}", flush=True)
    except Exception as e:
        print(f"[ISLAND MODEL] Pool exception: {e}", flush=True)
    
    if not results:
        return None
    
    # Pick the best feasible result
    from utils import check_feasibility
    best_result = None
    best_score = float('inf')
    
    for r in results:
        sol = {"operations": r["operations"]}
        feas = check_feasibility(prob_info, sol)
        if feas.get("feasible", False):
            if r["score"] < best_score:
                best_score = r["score"]
                best_result = sol
                print(f"[ISLAND MODEL] New best: score={best_score:.0f}", flush=True)
    
    if best_result is not None:
        print(f"[ISLAND MODEL] Best island score: {best_score:.0f} (from {len(results)} workers)", flush=True)
    
    return best_result