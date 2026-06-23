import time
import math
from geometry_oracle import ShapeCacher, GeometryOracle
from itertools import groupby
from micro_sa import optimize_daily_batch
from benders_master import BendersMaster, add_benders_cut
from benders_sub import evaluate_schedule
from ortools.sat.python import cp_model

def _candidate_positions(bay_w: float, bay_h: float,
                         placed_blocks: list,
                         blk_bb: tuple[float, float, float, float]) -> list[tuple[int, int]]:
    lx0, ly0, lx1, ly1 = blk_bb
    candidates = set()
    
    candidates.add((max(0, math.ceil(-lx0)), max(0, math.ceil(-ly0))))
    
    for b in placed_blocks:
        bb = b['bbox']
        x_right = math.ceil(bb[2] - lx0)
        y_top = math.ceil(bb[3] - ly0)
        
        candidates.add((x_right, y_top))
        candidates.add((max(0, math.ceil(-lx0)), y_top))
        candidates.add((x_right, max(0, math.ceil(-ly0))))

    valid_candidates = []
    for x, y in candidates:
        if x + lx1 <= bay_w + 1e-6 and y + ly1 <= bay_h + 1e-6:
            valid_candidates.append((int(x), int(y)))
            
    valid_candidates.sort(key=lambda p: p[0] + p[1])
    return valid_candidates[:50]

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

def _calculate_score(assignments, prob_info):
    w1 = prob_info.get("weights", {}).get("w1", 1.0)
    w2 = prob_info.get("weights", {}).get("w2", 1.0)
    w3 = prob_info.get("weights", {}).get("w3", 1.0)
    
    bays_data = prob_info["bays"]
    blocks_data = prob_info["blocks"]
    n_bays = len(bays_data)
    
    bay_areas = [b["width"] * b["height"] for b in bays_data]
    avg_area = sum(bay_areas) / n_bays if n_bays > 0 else 1
    u_factors = [avg_area / a for a in bay_areas]
    
    obj1 = 0
    obj3 = 0
    bay_loads = [0] * n_bays
    
    for a in assignments.values():
        bi = a["block_id"]
        bay_id = a["bay_id"]
        exit_t = a["exit_time"]
        
        obj1 += max(0, exit_t - blocks_data[bi]["due_date"])
        
        max_pref = max(blocks_data[bi]["bay_preferences"])
        obj3 += max_pref - blocks_data[bi]["bay_preferences"][bay_id]
        
        bay_loads[bay_id] += blocks_data[bi]["workload"]
        
    obj2 = 0
    if n_bays >= 2:
        obj2 = math.floor(max(abs(u_factors[j1] * bay_loads[j1] - u_factors[j2] * bay_loads[j2]) 
                              for j1 in range(n_bays) for j2 in range(n_bays) if j1 != j2))
                              
    return w1 * obj1 + w2 * obj2 + w3 * obj3

def algorithm(prob_info, timelimit=60):
    t_start = time.time()
    
    bays_data   = prob_info["bays"]
    blocks_data = prob_info["blocks"]
    n_bays      = len(bays_data)
    n_blocks    = len(blocks_data)
    
    shape_cacher = ShapeCacher(blocks_data)
    
    master = BendersMaster(prob_info)
    
    GLOBAL_BEST_SCORE = float('inf')
    GLOBAL_BEST_ASSIGNMENTS = None
    
    iteration = 0
    total_cuts = 0
    previous_schedule = None
    last_iter_time = 0.0
    
    print(f"[LBBD] Starting Anytime Benders Loop for {n_blocks} blocks. Timelimit: {timelimit}s")
    
    while time.time() - t_start + last_iter_time < timelimit - 5.0:
        iter_start = time.time()
        time_left = timelimit - 5.0 - (time.time() - t_start)
        
        solve_time_limit = min(5.0, time_left)
        status, obj, cp_schedule = master.solve(time_limit=solve_time_limit, previous_schedule=previous_schedule)
        
        if status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            print(f"[LBBD] Master problem INFEASIBLE or timeout. Search space exhausted. Iterations: {iteration}")
            break
            
        previous_schedule = cp_schedule
            
        print(f"[LBBD] Iter {iteration} | Master Obj: {obj:.2f} | Eval sub-problem...")
        
        # Path B: The Benders Cut
        is_feasible, cuts = evaluate_schedule(cp_schedule, prob_info, shape_cacher)
        
        if is_feasible:
            best_assignments = {}
            for b, bay, start in cp_schedule:
                proc = blocks_data[b]["processing_time"]
                best_assignments[b] = {
                    "block_id": b, "bay_id": bay,
                    "x": 0, "y": 0, "orient_idx": 0,
                    "entry_time": start, "exit_time": start + proc
                }
            final_obj = _calculate_score(best_assignments, prob_info)
            if final_obj < GLOBAL_BEST_SCORE:
                GLOBAL_BEST_SCORE = final_obj
                GLOBAL_BEST_ASSIGNMENTS = best_assignments
            break
            
        if not is_feasible:
            cuts.sort(key=lambda c: len(c[0]))
            top_cuts = cuts[:20]
            total_cuts += len(top_cuts)
            print(f"[LBBD] Extracted {len(cuts)} cuts, pruning down to top {len(top_cuts)} most lethal cuts. (Total active: {total_cuts})")
            for c in top_cuts:
                iis, c_bay, c_day = c
                add_benders_cut(master.model, master.variables, iis, c_bay, c_day)
                
        seq = [{'block_id': b, 'bay_id': bay, 'start_time': start} for b, bay, start in cp_schedule]
        seq.sort(key=lambda x: (x['start_time'], x['bay_id']))
        
        assignments = {}
        oracles = {bay_id: GeometryOracle(bays_data[bay_id]["width"], bays_data[bay_id]["height"], shape_cacher) 
                   for bay_id in range(n_bays)}
                   
        for (cp_start, bay_id), group in groupby(seq, key=lambda x: (x['start_time'], x['bay_id'])):
            batch_items = list(group)
            
            for item in batch_items:
                bi = item['block_id']
                r_time = blocks_data[bi]["release_time"]
                proc = blocks_data[bi]["processing_time"]
                
                oracle = oracles[bay_id]
                best_placement = None
                best_entry = float('inf')
                search_origin = max(r_time, cp_start)
                
                # Limit to the primary bay only for maximum speed
                # If it fails here, the right-shift fallback below will exhaustively search all bays
                bay_order = [bay_id]
                
                for bid in bay_order:
                    oracle = oracles[bid]
                    
                    # Check only the first orientation for maximum speed
                    for oi in [0]:
                        shape = shape_cacher.get_shape(bi, oi)
                        blk_bb = shape['bbox']
                        
                        candidates = _candidate_positions(bays_data[bid]["width"], bays_data[bid]["height"], oracle.placed_blocks, blk_bb)
                        if not candidates:
                            # Try the absolute origin just in case
                            cx = max(0, math.ceil(-blk_bb[0]))
                            cy = max(0, math.ceil(-blk_bb[1]))
                            eff_w = cx + blk_bb[2]
                            eff_h = cy + blk_bb[3]
                            if eff_w <= bays_data[bid]["width"] + 1e-6 and eff_h <= bays_data[bid]["height"] + 1e-6:
                                candidates = [(int(cx), int(cy))]
                        
                        # Check up to 30 candidates to find a good spatial slot without checking all 50
                        for cx, cy in candidates[:30]:
                            entry, exit_t = oracle.find_earliest_slot(bi, cx, cy, oi, search_origin, proc)
                            if entry is not None:
                                if entry < best_entry:
                                    best_entry = entry
                                    best_placement = (bid, cx, cy, oi, entry, exit_t)
                                # Break early if we found a perfect slot
                                if entry == search_origin:
                                    break
                        if best_entry == search_origin:
                            break
                    if best_entry == search_origin:
                        break
                        
                    # PRESSURE VALVE: Bay Spillover
                    # If we just checked the assigned bay and the placement is > 7 days (168 hours) delayed or None, 
                    # spill over and check all other bays.
                    if len(bay_order) == 1 and best_entry > search_origin + 168:
                        other_bays = [b for b in range(n_bays) if b != bay_id]
                        bay_order.extend(other_bays)
                        
                    # If we found a placement with < 24h delay, just accept it to save time
                    if best_entry <= search_origin + 24:
                        break
                        
                # 100% Guaranteed Placement Fallback (The Aggressive Right-Shift)
                # If for some reason we STILL didn't find a placement, force it to the end of the bay
                if best_placement is None:
                    best_fallback = None
                    best_fallback_entry = float('inf')
                    
                    all_bays = [bay_id] + [b for b in range(n_bays) if b != bay_id]
                    for bid in all_bays:
                        fit_oi = None
                        fit_cx = 0
                        fit_cy = 0
                        for oi in range(len(blocks_data[bi]["shape"])):
                            shape = shape_cacher.get_shape(bi, oi)
                            blk_bb = shape['bbox']
                            eff_w = math.ceil(-blk_bb[0] - 1e-6) + blk_bb[2]
                            eff_h = math.ceil(-blk_bb[1] - 1e-6) + blk_bb[3]
                            if eff_w <= bays_data[bid]["width"] + 1e-6 and eff_h <= bays_data[bid]["height"] + 1e-6:
                                fit_oi = oi
                                fit_cx = max(0, math.ceil(-shape['bbox'][0]))
                                fit_cy = max(0, math.ceil(-shape['bbox'][1]))
                                break
                                
                        if fit_oi is not None:
                            entry = search_origin
                            if oracles[bid].placed_blocks:
                                entry = max(entry, max(b['exit_time'] for b in oracles[bid].placed_blocks))
                            
                            # Accept the placement that yields the earliest possible exit_time
                            if entry < best_fallback_entry:
                                best_fallback_entry = entry
                                best_fallback = (bid, fit_cx, fit_cy, fit_oi, entry, entry + proc)
                                
                    if best_fallback is not None:
                        best_placement = best_fallback
                    else:
                        entry = search_origin
                        if oracles[bay_id].placed_blocks:
                            entry = max(entry, max(b['exit_time'] for b in oracles[bay_id].placed_blocks))
                        best_placement = (bay_id, 0, 0, 0, entry, entry + proc)
                    
                b_id, cx, cy, oi, entry, exit_t = best_placement
                oracles[b_id].add_block(bi, cx, cy, oi, entry, exit_t)
                assignments[bi] = {
                    "block_id": bi, "bay_id": b_id,
                    "x": cx, "y": cy, "orient_idx": oi,
                    "entry_time": entry, "exit_time": exit_t
                }
                
        # --- THE NUCLEAR FAILSAFE ---
        if len(assignments) < len(prob_info['blocks']):
            bay_end_times = {b: max([a['exit_time'] for a in assignments.values() if a['bay_id'] == b] + [0]) for b in range(n_bays)}
            assigned_ids = set(assignments.keys())
            for bi in range(len(prob_info['blocks'])):
                if bi not in assigned_ids:
                    best_failsafe_bay = 0
                    best_failsafe_time = float('inf')
                    best_orient_idx = 0
                    
                    shape0 = shape_cacher.get_shape(bi, 0)
                    blk_w0 = math.ceil(shape0['bbox'][2] - shape0['bbox'][0])
                    blk_h0 = math.ceil(shape0['bbox'][3] - shape0['bbox'][1])
                    
                    shape1 = shape_cacher.get_shape(bi, 1) if len(blocks_data[bi]["shape"]) > 1 else shape0
                    blk_w1 = math.ceil(shape1['bbox'][2] - shape1['bbox'][0])
                    blk_h1 = math.ceil(shape1['bbox'][3] - shape1['bbox'][1])
                    
                    for b in range(n_bays):
                        bay_w = bays_data[b]["width"]
                        bay_h = bays_data[b]["height"]
                        
                        fits_normal = (blk_w0 <= bay_w and blk_h0 <= bay_h)
                        fits_rotated = (blk_w1 <= bay_w and blk_h1 <= bay_h)
                        
                        if not (fits_normal or fits_rotated):
                            continue
                            
                        t = bay_end_times[b]
                        if t < best_failsafe_time:
                            best_failsafe_time = t
                            best_failsafe_bay = b
                            best_orient_idx = 0 if fits_normal else 1
                    
                    b_id = best_failsafe_bay
                    entry = max(blocks_data[bi]["release_time"], best_failsafe_time)
                    proc = blocks_data[bi]["processing_time"]
                    exit_t = entry + proc
                    
                    bay_end_times[b_id] = exit_t
                    
                    shape = shape_cacher.get_shape(bi, best_orient_idx)
                    cx = max(0, math.ceil(-shape['bbox'][0]))
                    cy = max(0, math.ceil(-shape['bbox'][1]))
                    
                    assignments[bi] = {
                        "block_id": bi, "bay_id": b_id,
                        "x": int(cx), "y": int(cy), 
                        "orient_idx": best_orient_idx,
                        "orientation": best_orient_idx,
                        "entry_time": entry, "exit_time": exit_t
                    }
        # ----------------------------
                
        current_score = _calculate_score(assignments, prob_info)
        
        if current_score < GLOBAL_BEST_SCORE:
            GLOBAL_BEST_SCORE = current_score
            GLOBAL_BEST_ASSIGNMENTS = assignments
            
        iteration += 1
        last_iter_time = time.time() - iter_start
        
    if GLOBAL_BEST_ASSIGNMENTS is None:
        return {"operations": {}}
        
    print(f"[LBBD] Finished. Iterations: {iteration}, Cuts added: {total_cuts}, Final Score: {GLOBAL_BEST_SCORE:.2f}")
    return {"operations": _build_operations(list(GLOBAL_BEST_ASSIGNMENTS.values()))}