import time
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

def algorithm(prob_info, timelimit=30):
    """Main entry point — ALNS Pipeline Wrapper with Macro Fusion."""
    n_blocks = len(prob_info['blocks'])
    if n_blocks > 250:
        import macro_fusion
        import utils
        print(f"[MACRO FUSION] Fusing Behemoth instance: {n_blocks} blocks", flush=True)
        try:
            macro_prob, fusion_map = macro_fusion.fuse_blocks(prob_info, target_n=150)
            n_macro = len(macro_prob['blocks'])
            print(f"[MACRO FUSION] Fusion complete: {n_macro} macro-blocks", flush=True)
            
            macro_sol = _run_algorithm_core(macro_prob, timelimit)
            
            if macro_sol and "operations" in macro_sol:
                feas = utils.check_feasibility(macro_prob, macro_sol)
                if feas.get("feasible", False):
                    print("[MACRO FUSION] Unpacking Macro Solution...", flush=True)
                    unpacked_sol = macro_fusion.unpack_blocks(macro_sol, fusion_map)
                    feas_unpacked = utils.check_feasibility(prob_info, unpacked_sol)
                    if feas_unpacked.get("feasible", False):
                        print("[MACRO FUSION] SUCCESS: Unpacked solution is feasible.", flush=True)
                        return unpacked_sol
                    else:
                        print(f"[MACRO FUSION] Unpacked solution infeasible: {feas_unpacked}", flush=True)
                else:
                    print(f"[MACRO FUSION] Macro solution infeasible: {feas}", flush=True)
        except Exception as e:
            print(f"[MACRO FUSION] Exception during fusion pipeline: {e}", flush=True)
            
        print("[MACRO FUSION] Fallback to original problem.", flush=True)
        
    return _run_algorithm_core(prob_info, timelimit)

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

def _run_algorithm_core(prob_info, timelimit=30):
    """Core ALNS Pipeline Wrapper."""
    # --- MOVE 2a: n_blocks-based dispatch ---
    n_blocks = len(prob_info['blocks'])

    if n_blocks <= 150:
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

    print(f"[V22a DISPATCH] n_blocks={n_blocks} timelimit={timelimit} tier={dispatch_tier} "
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
    safety_buffer = 10.0 if n_blocks > 250 else 5.0  # Move 3b: 10s buffer for behemoths (~14s/iter)
    remaining = timelimit - time_spent - safety_buffer
    
    # 2. Skip ALNS if insufficient time
    if remaining < 10.0:
        print(f"[ALNS_WRAPPER] Returning Hybrid safe incumbent (remaining={remaining:.1f}s, blocks={n_blocks}).")
        return safe_incumbent
    
    # 3. Extract initial sequence from Hybrid solution
    initial_seq = _solution_to_sequence(safe_incumbent)
    
    # 4. Optimize with ALNS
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