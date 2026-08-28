import time
import os
import random
import math
import numpy as np
import baseline_greedy
import utils
import geometry_oracle
import hybrid_engine
from sequence_packer import SequencePacker

def _build_operations(assignments: list[dict]) -> dict:
    buckets = {}
    for a in assignments:
        t_entry = int(a["entry_time"])
        t_exit = int(a["exit_time"])
        bid = a["block_id"]
        bay = a["bay_id"]
        buckets.setdefault(t_exit, []).append((0, "EXIT", bid, bay, None, None, None))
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

def algorithm(prob_info, timelimit=60):
    """
    World-Class Spatial-Temporal Block Scheduling & Packing Algorithm.
    
    Stage 1: Multi-Engine Tournament (Hybrid Engine, Pure EDD, and CP-SAT Seeding)
             All candidates are evaluated through SequencePacker under identical rules.
    Stage 2: Parallel Multi-Core Island ALNS across 6 CPU workers.
    """
    random.seed(42)
    np.random.seed(42)
    t_start = time.monotonic()
    deadline = t_start + float(timelimit)
    safety_buffer = 1.5
    search_deadline = deadline - safety_buffer
    
    n_blocks = len(prob_info["blocks"])
    best_solution = None
    best_objective = float('inf')
    initial_seq = None
    cacher = geometry_oracle.ShapeCacher(prob_info["blocks"])
    candidates = []

    # =========================================================================
    # STAGE 1: MULTI-ENGINE CONSTRUCTION TOURNAMENT
    # =========================================================================
    print(f"[STAGE 1] Initiating Multi-Engine Construction for {n_blocks} blocks (timelimit={timelimit}s)...", flush=True)

    # 1A: Hybrid Construction Engine (Primary Geometry-Aware Incumbent)
    h_time = max(12.0, min(50.0, timelimit * 0.22))
    remaining_total = search_deadline - time.monotonic()
    h_time = min(h_time, remaining_total)
    
    print(f"[STAGE 1A] Running Hybrid Construction Engine for {n_blocks} blocks (limit: {h_time:.1f}s)...", flush=True)
    try:
        hybrid_sol = hybrid_engine.algorithm(prob_info, timelimit=h_time)
        if hybrid_sol is not None:
            seq_h = _solution_to_sequence(hybrid_sol)
            packer_h = SequencePacker(prob_info, cacher)
            score_h, assigns_h = packer_h.evaluate_sequence(seq_h)
            if assigns_h is not None and score_h < float('inf'):
                sol_h = {"operations": _build_operations(assigns_h)}
                feas_h = utils.check_feasibility(prob_info, sol_h)
                if feas_h.get("feasible", False):
                    obj_h = feas_h["objective"]
                    candidates.append((obj_h, seq_h, sol_h, "Hybrid Engine"))
                    print(f"[STAGE 1A] Hybrid Evaluated on SequencePacker: Objective = {obj_h:.0f} (obj1={feas_h.get('obj1',0):.0f})", flush=True)
    except Exception as e:
        print(f"[STAGE 1A] Hybrid Exception: {e}", flush=True)

    # 1B: Pure EDD Candidate
    try:
        blocks_sorted = sorted(range(n_blocks), key=lambda i: (prob_info["blocks"][i]["due_date"], prob_info["blocks"][i].get("release_time", 0)))
        edd_seq = []
        for bi in blocks_sorted:
            b = prob_info["blocks"][bi]
            prefs = b.get("bay_preferences", [0] * len(prob_info["bays"]))
            bays_ordered = sorted(range(len(prob_info["bays"])), key=lambda x: prefs[x], reverse=True)
            chosen_bay = bays_ordered[0]
            chosen_orient = 0
            for bay_id in bays_ordered:
                for oi in range(len(b["shape"])):
                    shape = cacher.get_shape(bi, oi)['bbox']
                    eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                    eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                    if eff_w <= prob_info["bays"][bay_id]["width"] + 1e-6 and eff_h <= prob_info["bays"][bay_id]["height"] + 1e-6:
                        chosen_bay = bay_id
                        chosen_orient = oi
                        break
                else:
                    continue
                break
            edd_seq.append((bi, chosen_bay, chosen_orient))
            
        packer_edd = SequencePacker(prob_info, cacher)
        score_edd, assigns_edd = packer_edd.evaluate_sequence(edd_seq)
        if assigns_edd is not None and score_edd < float('inf'):
            sol_edd = {"operations": _build_operations(assigns_edd)}
            feas_edd = utils.check_feasibility(prob_info, sol_edd)
            if feas_edd.get("feasible", False):
                obj_edd = feas_edd["objective"]
                candidates.append((obj_edd, edd_seq, sol_edd, "Pure EDD"))
                print(f"[STAGE 1B] Pure EDD Evaluated: Objective = {obj_edd:.0f} (obj1={feas_edd.get('obj1',0):.0f})", flush=True)
    except Exception as e:
        print(f"[STAGE 1B] EDD Exception: {e}", flush=True)

    # 1C: CP-SAT Sequence Seeding
    cpsat_time = min(15.0, max(4.0, timelimit * 0.10))
    if search_deadline - time.monotonic() > cpsat_time + 15.0:
        print(f"[STAGE 1C] Solving Master Schedule with CP-SAT (limit: {cpsat_time:.1f}s)...", flush=True)
        try:
            from cpsat_scheduler import solve_cpsat_schedule
            master_schedule = solve_cpsat_schedule(prob_info, time_limit_seconds=cpsat_time)
            if master_schedule is not None:
                sorted_bids = sorted(range(n_blocks), key=lambda i: (master_schedule[i]["entry_time"], prob_info["blocks"][i]["due_date"]))
                cpsat_seq = []
                for bi in sorted_bids:
                    target_bay = master_schedule[bi]["bay_id"]
                    blk = prob_info["blocks"][bi]
                    chosen_orient = 0
                    for oi in range(len(blk["shape"])):
                        shape = cacher.get_shape(bi, oi)['bbox']
                        eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                        eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                        if eff_w <= prob_info["bays"][target_bay]["width"] + 1e-6 and eff_h <= prob_info["bays"][target_bay]["height"] + 1e-6:
                            chosen_orient = oi
                            break
                    cpsat_seq.append((bi, target_bay, chosen_orient))

                packer_cp = SequencePacker(prob_info, cacher)
                score_cp, assigns_cp = packer_cp.evaluate_sequence(cpsat_seq)
                if assigns_cp is not None and score_cp < float('inf'):
                    sol_cp = {"operations": _build_operations(assigns_cp)}
                    feas_cp = utils.check_feasibility(prob_info, sol_cp)
                    if feas_cp.get("feasible", False):
                        obj_cp = feas_cp["objective"]
                        candidates.append((obj_cp, cpsat_seq, sol_cp, "CP-SAT Seed"))
                        print(f"[STAGE 1C] CP-SAT Seed Evaluated: Objective = {obj_cp:.0f} (obj1={feas_cp.get('obj1',0):.0f})", flush=True)
        except Exception as e:
            print(f"[STAGE 1C] CP-SAT Exception: {e}", flush=True)

    # Pick the best tournament winner
    if candidates:
        candidates.sort(key=lambda x: x[0])
        best_objective, initial_seq, best_solution, source_name = candidates[0]
        print(f"[STAGE 1 BEST] Tournament Winner: {source_name} (Objective = {best_objective:.0f})", flush=True)

    # =========================================================================
    # STAGE 2: PARALLEL MULTI-CORE ISLAND ALNS OPTIMIZATION
    # =========================================================================
    remaining = search_deadline - time.monotonic()
    
    if remaining >= 8.0 and initial_seq is not None:
        cpu_cores = os.cpu_count() or 4
        num_workers = min(6, cpu_cores)
        
        print(f"[STAGE 2] Launching Parallel Island ALNS across {num_workers} CPU cores (remaining: {remaining:.1f}s)...", flush=True)
        from island_optimizer import run_island_alns
        try:
            island_sol = run_island_alns(prob_info, initial_seq, time_limit=remaining, num_workers=num_workers)
            if island_sol is not None:
                feas_island = utils.check_feasibility(prob_info, island_sol)
                if feas_island.get("feasible", False):
                    island_score = feas_island["objective"]
                    print(f"[STAGE 2] Island ALNS Result: Score = {island_score:.0f}", flush=True)
                    if island_score < best_objective:
                        best_objective = island_score
                        best_solution = island_sol
        except Exception as e:
            print(f"[STAGE 2] Island ALNS Exception: {e}", flush=True)
            # Fallback to single-worker ALNS
            from alns_optimizer import ALNSOptimizer
            optimizer = ALNSOptimizer(prob_info)
            rem2 = search_deadline - time.monotonic()
            if rem2 > 5.0:
                s, a = optimizer.optimize(time_limit=rem2, initial_sequence=initial_seq)
                if a is not None:
                    candidate_sol = {"operations": _build_operations(a)}
                    feas_c = utils.check_feasibility(prob_info, candidate_sol)
                    if feas_c.get("feasible", False) and feas_c["objective"] < best_objective:
                        best_solution = candidate_sol
                        best_objective = feas_c["objective"]

    # =========================================================================
    # FINAL RETURN
    # =========================================================================
    if best_solution is not None:
        print(f"[FINAL] Returning Best Valid Solution (Objective = {best_objective:.0f}).", flush=True)
        return best_solution
        
    print("[FINAL] Falling back to baseline greedy.", flush=True)
    return baseline_greedy.greedyalgorithm(prob_info, 10.0)