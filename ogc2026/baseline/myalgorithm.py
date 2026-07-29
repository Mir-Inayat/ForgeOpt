
def shadow_evaluate_macro(macro_prob, macro_sol):
    import utils
    feas_macro = utils.check_feasibility(macro_prob, macro_sol)
    if not feas_macro.get('feasible'):
        return feas_macro

    w1 = macro_prob.get('weights', {}).get('w1', 1.0)
    w2 = macro_prob.get('weights', {}).get('w2', 1.0)
    w3 = macro_prob.get('weights', {}).get('w3', 1.0)

    obj1_shadow = 0.0
    for exit_t_str, ops in macro_sol.get('operations', {}).items():
        exit_time = int(exit_t_str)
        for op in ops:
            if op['type'] == 'EXIT':
                b_id = op['block_id']
                block_data = macro_prob['blocks'][int(b_id)]
                if 'sub_block_due_dates' in block_data:
                    for d_i in block_data['sub_block_due_dates']:
                        if exit_time > d_i:
                            obj1_shadow += exit_time - d_i
                else:
                    dd = float(block_data['due_date'])
                    if exit_time > dd:
                        obj1_shadow += exit_time - dd

    feas_macro['obj1'] = obj1_shadow
    feas_macro['objective'] = w1 * obj1_shadow + w2 * feas_macro['obj2'] + w3 * feas_macro['obj3']
    return feas_macro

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

def _alns_island_worker(prob_info, alns_config, absolute_deadline, initial_sequence, seed):
    """
    Runs a complete ALNS optimization in an independent OS process.
    No shared state with other workers. Returns (score, operations_dict, seed, elapsed) or None.
    """
    import random
    import time
    t0 = time.monotonic()
    random.seed(seed)
    
    # We must compute time_limit dynamically since ALNSOptimizer uses time_limit internally
    time_limit = max(1.0, absolute_deadline - time.monotonic())
    
    from alns_optimizer import ALNSOptimizer
    
    try:
        optimizer = ALNSOptimizer(prob_info, **alns_config)
        best_score, best_assigns = optimizer.optimize(
            time_limit=time_limit,
            initial_sequence=initial_sequence
        )
        
        if best_assigns is not None:
            ops = _build_operations(best_assigns)
            elapsed = time.monotonic() - t0
            return {"score": best_score, "operations": ops, "seed": seed, "elapsed": elapsed}
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        print(f"[ISLAND worker seed={seed}] Exception: {e}\n{tb}", flush=True)
    
    return None

def algorithm(prob_info, timelimit=60):
    import random
    import numpy as np
    import time
    start = time.monotonic()
    hard_deadline = start + max(0.0, float(timelimit))
    safety_reserve = min(1.5, max(0.25, 0.10 * timelimit))
    search_deadline = hard_deadline - safety_reserve
    
    random.seed(42)
    np.random.seed(42)
    from solver_profiler import PROFILER
    PROFILER.reset()
    PROFILER.start_timer("total_pipeline")
    """Main entry point — ALNS Pipeline Wrapper."""
    try:
        sol = _alns_pipeline(prob_info, start, search_deadline, timelimit)
    except Exception as e:
        print(f"[ALNS_WRAPPER] Exception: {e}")
        rem = max(0.0, search_deadline - time.monotonic())
        sol = baseline_greedy.greedyalgorithm(prob_info, rem)
    PROFILER.stop_timer("total_pipeline")
    out_path = os.environ.get("OGC_PROFILE_OUTPUT")
    if out_path:
        PROFILER.dump_json(out_path)
    return sol

def _alns_pipeline(prob_info, start, search_deadline, original_timelimit):
    from solver_profiler import PROFILER
    n_blocks = len(prob_info["blocks"])

    if n_blocks > 250:
        # BEHEMOTH TIER C (Macro Fusion)
        print(f"[MACRO FUSION] Fusing Behemoth instance: {n_blocks} blocks", flush=True)
        t_fusion = time.monotonic()
        import macro_fusion
        try:
            PROFILER.start_timer("macro_fusion")
            macro_prob, fusion_map = macro_fusion.fuse_blocks(prob_info, target_n=150)
            PROFILER.stop_timer("macro_fusion")
            n_macro = len(macro_prob['blocks'])
            print(f"[MACRO FUSION] Fusion complete: {n_macro} macro-blocks ({time.monotonic()-t_fusion:.1f}s)", flush=True)
            
            import hybrid_engine
            remaining_total = search_deadline - time.monotonic()
            hybrid_time = min(4.0, remaining_total)
            if hybrid_time <= 0:
                print("[MACRO FUSION] Out of time before hybrid engine.", flush=True)
                return None
                
            print(f"[MACRO FUSION] Running Hybrid Engine on macro instance (limit: {hybrid_time:.1f}s)", flush=True)
            PROFILER.start_timer("hybrid_engine")
            safe_incumbent_macro = hybrid_engine.algorithm(macro_prob, timelimit=hybrid_time)
            PROFILER.stop_timer("hybrid_engine")

            remaining = search_deadline - time.monotonic()
            
            from alns_optimizer import ALNSOptimizer
            optimizer = ALNSOptimizer(macro_prob)
            
            PROFILER.start_timer("alns_optimize")
            if safe_incumbent_macro is not None:
                initial_seq = _solution_to_sequence(safe_incumbent_macro)
                if remaining > 0:
                    best_score, best_assigns = optimizer.optimize(time_limit=remaining, initial_sequence=initial_seq)
                else:
                    best_score, best_assigns = None, None
            else:
                print("[MACRO FUSION] WARNING: TIER_C_HYBRID_FAILED. Falling back to naive-EDD.", flush=True)
                if remaining > 0:
                    best_score, best_assigns = optimizer.optimize(time_limit=remaining)
                else:
                    best_score, best_assigns = None, None
            PROFILER.stop_timer("alns_optimize")
            
            macro_sol = None
            if best_assigns is not None:
                macro_sol = {"operations": _build_operations(best_assigns)}
            
            if macro_sol is not None:
                try:
                    print("[MACRO FUSION] Unpacking Macro Solution...", flush=True)
                    PROFILER.start_timer("macro_unpack")
                    import utils
                    feas_macro = shadow_evaluate_macro(macro_prob, macro_sol)
                    if not feas_macro.get('feasible'):
                        print('MACRO INFEASIBLE STAGE:', feas_macro.get('stage'), 'VIOLS:', feas_macro.get('violations', [])[:5], flush=True)
                    print(f"[CHECKPOINT A] Macro Score: {feas_macro.get('objective')} (Z1={feas_macro.get('obj1')}, Z2={feas_macro.get('obj2')}, Z3={feas_macro.get('obj3')})", flush=True)

                    unpacked_sol = macro_fusion.unpack_blocks(macro_sol, fusion_map)
                    PROFILER.stop_timer("macro_unpack")
                    
                    # CHECKPOINT B: Evaluate directly on prob_info without repairs
                    feas_unpacked = utils.check_feasibility(prob_info, unpacked_sol)
                    print(f"[CHECKPOINT B] Unpacked Score: {feas_unpacked.get('objective')} (Z1={feas_unpacked.get('obj1')}, Z2={feas_unpacked.get('obj2')}, Z3={feas_unpacked.get('obj3')})", flush=True)

                    assert feas_macro.get("obj3") == feas_unpacked.get("obj3"), f"Z3 PARITY FAILURE: Z3_A={feas_macro.get('obj3')}, Z3_B={feas_unpacked.get('obj3')}"
                    assert feas_macro.get("obj1") == feas_unpacked.get("obj1"), f"Z1 PARITY FAILURE: Z1_A={feas_macro.get('obj1')}, Z1_B={feas_unpacked.get('obj1')}"
                    print("ASSERT PASSED: Z3_A == Z3_B AND Z1_A == Z1_B", flush=True)
                    
                    return unpacked_sol
                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    print(f"[MACRO FUSION] Validation Error: {e}", flush=True)
                    return macro_sol
            return None
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"[MACRO FUSION] Exception: {e}")

    # Scale Hybrid budget: larger problems need more initial time
    if n_blocks <= 150:
        hybrid_budget_frac = 0.25
    elif n_blocks <= 250:
        hybrid_budget_frac = 0.35
    else:
        hybrid_budget_frac = 1.0
        
    hybrid_time = max(15.0, original_timelimit * hybrid_budget_frac)
    if n_blocks > 250:
        hybrid_time = original_timelimit - 5.0
        
    remaining_total = search_deadline - time.monotonic()
    hybrid_time = min(hybrid_time, remaining_total)
    
    if hybrid_time <= 0:
        print("[ALNS_WRAPPER] Out of time before hybrid phase.")
        return None
    
    # 1. Generate Safe Incumbent using Hybrid Engine
    print(f"[ALNS_WRAPPER] Hybrid phase for {n_blocks} blocks (limit: {hybrid_time:.1f}s)")
    import hybrid_engine
    PROFILER.start_timer("hybrid_engine")
    safe_incumbent = hybrid_engine.algorithm(prob_info, timelimit=hybrid_time)
    PROFILER.stop_timer("hybrid_engine")
    
    remaining = search_deadline - time.monotonic()
    
    # 2. Skip ALNS if insufficient time or huge instance
    if remaining < min(10.0, original_timelimit * 0.2) or n_blocks > 250:
        print(f"[ALNS_WRAPPER] Returning Hybrid safe incumbent (remaining={remaining:.1f}s, blocks={n_blocks}).")
        return safe_incumbent
    
    # 3. Extract initial sequence from Hybrid solution
    initial_seq = _solution_to_sequence(safe_incumbent)
    
    # 4. Optimize with ALNS
    print(f"[ALNS_WRAPPER] ALNS Optimization Phase for {n_blocks} blocks (limit: {remaining:.1f}s)")
    from alns_optimizer import ALNSOptimizer
    
    if n_blocks <= 150:
        dispatch_tier = "LEGACY_TIER_A_CURRENT"
        alns_config = {}
    elif n_blocks <= 250:
        dispatch_tier = "BANDIT_DESTROY_ONLY_TIER_B"
        alns_config = {
            "use_legacy_selection": False,
            "use_legacy_repair_override": True,
        }
    else:
        dispatch_tier = "MACRO_TIER_C_CURRENT"
        alns_config = {}

    print(f"[V22a DISPATCH] n_blocks={n_blocks} timelimit={original_timelimit} tier={dispatch_tier} alns_config={alns_config}", flush=True)
    
    n_workers = int(os.environ.get("WORKER_COUNT", "1"))
    if n_blocks > 150 and n_blocks <= 250 and n_workers > 1:
        # F2: Island Model
        print(f"[ISLAND MODEL] Activating {n_workers} workers for Tier B", flush=True)
        from concurrent.futures import ProcessPoolExecutor, as_completed
        import utils
        
        # We need an absolute deadline for workers. Parent reserves 2.0s for aggregation and cleanup.
        parent_finalize_reserve = 2.0
        absolute_worker_deadline = search_deadline - parent_finalize_reserve
        
        # Check if we have enough time to even spawn (assume 5s minimum to do any ALNS work + spawn overhead)
        if absolute_worker_deadline - time.monotonic() < 5.0:
            print("[ISLAND MODEL] Insufficient time for islands, falling back to hybrid.")
            return safe_incumbent
            
        edd_seq = _generate_edd_sequence(prob_info)
        worker_configs = [
            (initial_seq, 42),
            (initial_seq, 137),
            (edd_seq, 256),
            (edd_seq, 999),
        ][:n_workers]
        
        results = []
        PROFILER.start_timer("alns_islands")
        spawn_t0 = time.monotonic()
        try:
            with ProcessPoolExecutor(max_workers=n_workers) as pool:
                futures = {}
                for seq, seed in worker_configs:
                    f = pool.submit(
                        _alns_island_worker,
                        prob_info, alns_config, absolute_worker_deadline, seq, seed
                    )
                    futures[f] = seed
                
                spawn_elapsed = time.monotonic() - spawn_t0
                print(f"[ISLAND MODEL] Spawned {len(worker_configs)} workers in {spawn_elapsed:.2f}s. Awaiting results...", flush=True)
                
                # We wait until the deadline. Add 3 seconds grace for them to return after internal timeout.
                wait_time = max(1.0, absolute_worker_deadline - time.monotonic() + 3.0)
                for f in as_completed(futures, timeout=wait_time):
                    seed = futures[f]
                    try:
                        r = f.result(timeout=1.0)
                        if r is not None:
                            print(f"[ISLAND MODEL] Worker seed={seed} finished. Score={r['score']:.0f}, elapsed={r['elapsed']:.1f}s", flush=True)
                            results.append(r)
                        else:
                            print(f"[ISLAND MODEL] Worker seed={seed} returned None", flush=True)
                    except Exception as e:
                        print(f"[ISLAND MODEL] Worker seed={seed} exception: {e}", flush=True)
        except Exception as e:
            print(f"[ISLAND MODEL] Pool exception: {e}", flush=True)
        PROFILER.stop_timer("alns_islands")
        
        # Parent aggregation
        agg_t0 = time.monotonic()
        best_result = None
        best_score = float('inf')
        
        for r in results:
            sol = {"operations": r["operations"]}
            feas = utils.check_feasibility(prob_info, sol)
            if feas.get("feasible", False):
                if r["score"] < best_score:
                    best_score = r["score"]
                    best_result = sol
                    print(f"[ISLAND MODEL] New best feasible from island: {best_score:.0f}", flush=True)
            else:
                print(f"[ISLAND MODEL] WARNING: Worker returned INFEASIBLE schedule (Stage {feas.get('stage')})", flush=True)
                
        agg_elapsed = time.monotonic() - agg_t0
        print(f"[ISLAND MODEL] Aggregation took {agg_elapsed:.2f}s. Winner best_score={best_score:.0f}", flush=True)
        
        if best_result is not None:
            return best_result
        else:
            print("[ISLAND MODEL] No feasible results from workers! Returning Hybrid safe incumbent.", flush=True)
            return safe_incumbent
    
    else:
        # Standard Single-Worker ALNS
        optimizer = ALNSOptimizer(prob_info, **alns_config)
        
        PROFILER.start_timer("alns_optimize")
        if remaining > 0:
            best_score, best_assigns = optimizer.optimize(time_limit=remaining, initial_sequence=initial_seq)
        else:
            best_score, best_assigns = None, None
        PROFILER.stop_timer("alns_optimize")
    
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