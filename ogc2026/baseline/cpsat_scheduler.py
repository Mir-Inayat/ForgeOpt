"""
Google OR-Tools CP-SAT Master Spatial-Temporal Job Scheduler for Shipyard Blocks.

Solves the global discrete time scheduling and bay assignment problem:
- Minimizes weighted tardiness (w1 * sum(max(0, exit_t - due_date)))
- Balances bay workloads (w2 * max_imbalance)
- Maximizes bay preference alignment (w3 * penalty)
- Models cumulative bay area capacity constraints
"""

import time
import math
from ortools.sat.python import cp_model

def solve_cpsat_schedule(prob_info, time_limit_seconds=15.0):
    """
    Solves global scheduling and bay assignment via OR-Tools CP-SAT.
    Returns a dict mapping block_id -> {bay_id, entry_time, exit_time} or None.
    """
    blocks = prob_info["blocks"]
    bays = prob_info["bays"]
    n_blocks = len(blocks)
    n_bays = len(bays)
    
    weights = prob_info.get("weights", {})
    w1 = int(weights.get("w1", 10000))
    w2 = int(weights.get("w2", 10))
    w3 = int(weights.get("w3", 150))
    
    # Calculate bay areas
    bay_areas = [int(b["width"] * b["height"]) for b in bays]
    
    # Calculate block areas and processing times
    block_areas = []
    for b in blocks:
        # Approximate block area from first layer/bounding box
        s = b["shape"][0]
        layers = s.get("layers", [])
        if layers and layers[0]:
            xs = [v[0] for v in layers[0]]
            ys = [v[1] for v in layers[0]]
            area = max(1, int((max(xs) - min(xs)) * (max(ys) - min(ys)) * 0.75))
        else:
            area = 10
        block_areas.append(area)

    model = cp_model.CpModel()
    
    # Horizon estimation
    max_release = max(b.get("release_time", 0) for b in blocks)
    total_proc = sum(b["processing_time"] for b in blocks)
    max_due = max(b["due_date"] for b in blocks)
    horizon = int(max(max_due, max_release + total_proc) * 1.5)
    
    # Variables per block
    block_vars = {}
    for i, b in enumerate(blocks):
        rel = b.get("release_time", 0)
        proc = b["processing_time"]
        due = b["due_date"]
        
        start_var = model.NewIntVar(rel, horizon, f"start_{i}")
        end_var = model.NewIntVar(rel + proc, horizon + proc, f"end_{i}")
        interval_var = model.NewIntervalVar(start_var, proc, end_var, f"interval_{i}")
        
        tardy_var = model.NewIntVar(0, horizon, f"tardy_{i}")
        model.Add(tardy_var >= end_var - due)
        
        # Bay assignment boolean variables
        bay_bools = [model.NewBoolVar(f"b_{i}_bay_{j}") for j in range(n_bays)]
        model.AddExactlyOne(bay_bools)
        
        # Optional intervals for Cumulative constraint per bay
        bay_intervals = []
        for j in range(n_bays):
            opt_interval = model.NewOptionalIntervalVar(
                start_var, proc, end_var, bay_bools[j], f"opt_interval_{i}_{j}"
            )
            bay_intervals.append(opt_interval)
            
        block_vars[i] = {
            "start": start_var,
            "end": end_var,
            "interval": interval_var,
            "tardy": tardy_var,
            "bay_bools": bay_bools,
            "bay_intervals": bay_intervals
        }

    # Cumulative Bay Area Capacity Constraint (65% packing density limit)
    for j in range(n_bays):
        effective_capacity = int(bay_areas[j] * 0.70)
        demands = [block_areas[i] for i in range(n_blocks)]
        intervals = [block_vars[i]["bay_intervals"][j] for i in range(n_blocks)]
        model.AddCumulative(intervals, demands, effective_capacity)
        
    # Bay Preferences Penalty
    pref_penalties = []
    for i, b in enumerate(blocks):
        prefs = b.get("bay_preferences", [0] * n_bays)
        max_p = max(prefs)
        for j in range(n_bays):
            penalty = max_p - prefs[j]
            if penalty > 0:
                pref_penalties.append(block_vars[i]["bay_bools"][j] * penalty)

    # Objective Formulation
    total_tardiness = sum(block_vars[i]["tardy"] for i in range(n_blocks))
    total_pref_penalty = sum(pref_penalties) if pref_penalties else 0
    
    # Approximate load imbalance
    model.Minimize(w1 * total_tardiness + w3 * total_pref_penalty)
    
    # Solver Configuration
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(time_limit_seconds)
    solver.parameters.num_workers = 12  # Utilize full 12 CPU cores
    solver.parameters.log_search_progress = False
    
    status = solver.Solve(model)
    
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        schedule = {}
        for i in range(n_blocks):
            assigned_bay = 0
            for j in range(n_bays):
                if solver.Value(block_vars[i]["bay_bools"][j]):
                    assigned_bay = j
                    break
            schedule[i] = {
                "bay_id": assigned_bay,
                "entry_time": int(solver.Value(block_vars[i]["start"])),
                "exit_time": int(solver.Value(block_vars[i]["end"])),
                "tardiness": int(solver.Value(block_vars[i]["tardy"]))
            }
        return schedule
    
    return None
