"""
Parallel Multi-Worker Island ALNS Optimizer.
Runs independent ALNS optimization across multiple CPU cores and returns the global best solution.
"""

import time
import os
import random
from concurrent.futures import ProcessPoolExecutor, as_completed
from alns_optimizer import ALNSOptimizer
from sequence_packer import SequencePacker
from geometry_oracle import ShapeCacher
import utils

def _island_worker_task(prob_info, initial_sequence, time_limit, seed, worker_id):
    """Independent worker running on a dedicated CPU core."""
    random.seed(seed)
    t0 = time.monotonic()
    
    try:
        opt = ALNSOptimizer(prob_info)
        best_score, best_assigns = opt.optimize(time_limit=time_limit, initial_sequence=initial_sequence)
        
        if best_assigns is not None:
            # Build operations
            buckets = {}
            for a in best_assigns:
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
                
            sol = {"operations": operations}
            feas = utils.check_feasibility(prob_info, sol)
            if feas.get("feasible", False):
                return {
                    "worker_id": worker_id,
                    "seed": seed,
                    "score": feas["objective"],
                    "sol": sol,
                    "elapsed": time.monotonic() - t0
                }
    except Exception as e:
        print(f"[ISLAND WORKER {worker_id}] Exception: {e}", flush=True)
        
    return None

def run_island_alns(prob_info, initial_sequence, time_limit=60.0, num_workers=6):
    """
    Spawns multiple parallel ALNS workers across CPU cores.
    Returns the best feasible solution.
    """
    if time_limit < 10.0 or num_workers <= 1:
        # Fallback to single worker
        opt = ALNSOptimizer(prob_info)
        best_score, best_assigns = opt.optimize(time_limit=time_limit, initial_sequence=initial_sequence)
        if best_assigns is not None:
            buckets = {}
            for a in best_assigns:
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
            return {"operations": operations}
        return None

    # Multi-process execution
    best_sol = None
    best_score = float('inf')
    
    seeds = [42 + i * 17 for i in range(num_workers)]
    worker_time = max(5.0, time_limit - 2.0)
    
    print(f"[PARALLEL ISLAND] Launching {num_workers} parallel workers on 12-core CPU (limit: {worker_time:.1f}s each)...", flush=True)
    
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        futures = {
            executor.submit(_island_worker_task, prob_info, initial_sequence, worker_time, seeds[i], i): i
            for i in range(num_workers)
        }
        
        for future in as_completed(futures):
            res = future.result()
            if res is not None:
                score = res["score"]
                print(f"[PARALLEL ISLAND] Worker {res['worker_id']} (seed={res['seed']}) finished: Score = {score:.0f}", flush=True)
                if score < best_score:
                    best_score = score
                    best_sol = res["sol"]
                    
    print(f"[PARALLEL ISLAND] Global Best Across Islands: {best_score:.0f}", flush=True)
    return best_sol
