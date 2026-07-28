import time
import math
from geometry_oracle import ShapeCacher, GeometryOracle
from scheduling_agent import SchedulingAgent
from itertools import groupby
from micro_sa import optimize_daily_batch

def _candidate_positions(bay_w: float, bay_h: float,
                         placed_blocks: list,
                         blk_bb: tuple[float, float, float, float]) -> list[tuple[int, int]]:
    lx0, ly0, lx1, ly1 = blk_bb
    candidates = set()
    
    # Origin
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
            
    # Sort by bottom-left proximity to prioritize tighter packs
    valid_candidates.sort(key=lambda p: p[0] + p[1])
    
    # Cap candidates to the 50 closest corners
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

def algorithm(prob_info, timelimit=60):
    t_start = time.monotonic()

    bays_data   = prob_info["bays"]
    blocks_data = prob_info["blocks"]
    n_bays      = len(bays_data)
    n_blocks    = len(blocks_data)

    # print(f"[MyAlgo] Instance : {prob_info.get('name', '?')}")
    # print(f"[MyAlgo] Bays     : {n_bays}  |  Blocks : {n_blocks}")
    # print(f"[MyAlgo] Phase 4: The Optimization (Gravity Slide & Bay Swap)")
    
    shape_cacher = ShapeCacher(blocks_data)
    
    # Dynamic Scaling Heuristics based on block count
    if n_blocks >= 200:
        cp_time_limit = min(20.0, timelimit * 0.40)
        gravity_steps_limit = 20
        agent = SchedulingAgent(prob_info, shape_cacher, safety_factor=0.95)
    elif n_blocks >= 100:
        cp_time_limit = min(25.0, timelimit * 0.45)
        gravity_steps_limit = 20
        agent = SchedulingAgent(prob_info, shape_cacher, safety_factor=1.10)
    else:
        cp_time_limit = min(30.0, timelimit * 0.50)
        gravity_steps_limit = 20
        agent = SchedulingAgent(prob_info, shape_cacher, safety_factor=1.20)
        
    cp_sequence = agent.solve(time_limit_sec=cp_time_limit)
    
    elapsed_cp = time.monotonic() - t_start
    
    if cp_sequence:
        # print(f"[MyAlgo] CP Solver finished in {elapsed_cp:.2f}s. Placing blocks via Sequence...")
        pass
    else:
        # print(f"[MyAlgo] CP Solver failed! Falling back to Priority Index.")
        cp_sequence = []
        
        # DEPRECATED 2026-07-19: workload weighting misaligned with
        # portal Z1 objective. See directive Z1.7. Retained for
        # rollback reference.
        # def compute_priority_scores(blocks, current_time=0.0, alpha=0.5, gamma=2.0, beta=0.5, epsilon=1e-9):
        #     if not blocks:
        #         return []
        #     def workload(block):
        #         if 'workload' in block:
        #             return max(float(block['workload']), 0.0)
        #         return max(float(block.get('area', 0.0)) * float(block['processing_time']), 0.0)
        #     workloads = [workload(block) for block in blocks]
        #     mean_workload = max(sum(workloads) / len(workloads), epsilon)
        #     def priority(item):
        #         block, block_workload = item
        #         due_date = float(block['due_date'])
        #         release_time = float(block.get('release_time', 0.0))
        #         processing_time = max(float(block['processing_time']), epsilon)
        #         effective_time = max(float(current_time), release_time)
        #         time_to_due = due_date - effective_time
        #         slack = time_to_due - processing_time
        #         critical_ratio = time_to_due / processing_time
        #         cr_urgency = 1.0 / max(critical_ratio, epsilon)
        #         positive_slack = max(slack, epsilon)
        #         slack_urgency = processing_time / positive_slack
        #         lateness_risk = max(0.0, -slack) / processing_time
        #         gravity = (block_workload / mean_workload) ** beta
        #         return gravity * (cr_urgency + alpha * slack_urgency + gamma * lateness_risk)
        #     blocks_with_idx = [{'block': b, 'idx': i} for i, b in enumerate(blocks)]
        #     ranked = [(priority((item['block'], block_workload)), item) for item, block_workload in zip(blocks_with_idx, workloads)]
        #     ranked.sort(key=lambda pair: (-pair[0], float(pair[1]['block']['due_date']), -float(pair[1]['block']['processing_time'])))
        #     return [item['idx'] for _, item in ranked]

        def compute_priority_scores_U(blocks, current_time=0.0, alpha=0.5, gamma=2.0, epsilon=1e-9):
            if not blocks:
                return []
        
            def priority(item):
                block = item['block']
                due_date = float(block['due_date'])
                release_time = float(block.get('release_time', 0.0))
                processing_time = max(float(block['processing_time']), epsilon)
                
                effective_time = max(float(current_time), release_time)
                time_to_due = due_date - effective_time
                slack = time_to_due - processing_time
                
                critical_ratio = time_to_due / processing_time
                cr_urgency = 1.0 / max(critical_ratio, epsilon)
                
                positive_slack = max(slack, epsilon)
                slack_urgency = processing_time / positive_slack
                lateness_risk = max(0.0, -slack) / processing_time
                
                return (cr_urgency + alpha * slack_urgency + gamma * lateness_risk)
        
            blocks_with_idx = [{'block': b, 'idx': i} for i, b in enumerate(blocks)]
            ranked = [(priority(item), item) for item in blocks_with_idx]
            
            # Sort descending by priority score, tie-break by due date then -processing_time
            ranked.sort(key=lambda pair: (-pair[0], float(pair[1]['block']['due_date']), -float(pair[1]['block']['processing_time'])))
            
            return [item['idx'] for _, item in ranked]

        sorted_indices = compute_priority_scores_U(blocks_data)
        for i in sorted_indices:
            cp_sequence.append({
                'block_id': i,
                'bay_id': None,
                'start_time': blocks_data[i]['release_time']
            })

    oracles = [GeometryOracle(b["width"], b["height"], shape_cacher) for b in bays_data]
    assignments = {}
    
    # Sort for groupby
    cp_sequence.sort(key=lambda x: (x['start_time'], x['bay_id'] if x['bay_id'] is not None else -1))
    
    deadline = t_start + max(0.0, float(timelimit))
    
    for (cp_start, bay_id), group in groupby(cp_sequence, key=lambda x: (x['start_time'], x['bay_id'])):
        batch_items = list(group)
        
        # Try Micro-SA for the batch if it has a designated bay
        if bay_id is not None and time.monotonic() < deadline:
            best_assignments, cost = optimize_daily_batch(
                oracles[bay_id], batch_items, blocks_data, shape_cacher, 
                bays_data[bay_id], cp_start, gravity_steps_limit, _candidate_positions, max_iterations=20, deadline=deadline
            )
            
            if best_assignments is not None and len(best_assignments) == len(batch_items):
                # Commit the assignments from Micro-SA
                for a in best_assignments:
                    bi = a["block_id"]
                    cx = a["x"]
                    cy = a["y"]
                    oi = a["orient_idx"]
                    entry = a["entry_time"]
                    exit_t = a["exit_time"]
                    
                    oracles[bay_id].add_block(bi, cx, cy, oi, entry, exit_t)
                    assignments[bi] = a
                continue
                
        # Fallback to standard placement if bay_id is None or Micro-SA returned None
        for item in batch_items:
            bi = item['block_id']
            r_time = blocks_data[bi]["release_time"]
            proc = blocks_data[bi]["processing_time"]
            
            # Intra-Day Bay Swap Fallback
            bays_ordered = []
            if bay_id is not None:
                bays_ordered.append(bay_id)
                other_bays = [b for b in range(n_bays) if b != bay_id]
                prefs = blocks_data[bi].get("bay_preferences", [0]*n_bays)
                other_bays.sort(key=lambda b: prefs[b], reverse=True)
                bays_ordered.extend(other_bays)
            else:
                prefs = blocks_data[bi].get("bay_preferences", [0]*n_bays)
                bays_ordered = sorted(range(n_bays), key=lambda b: prefs[b], reverse=True)
            
            best_placement = None
            best_entry = float('inf')
            search_origin = max(r_time, cp_start)
            
            past_deadline = time.monotonic() > deadline
            
            if not past_deadline:
              for b_id in bays_ordered:
                if time.monotonic() > deadline:
                    break
                oracle = oracles[b_id]
                for oi in range(len(blocks_data[bi]["shape"])):
                    shape = shape_cacher.get_shape(bi, oi)
                    blk_bb = shape['bbox']
                    
                    eff_w = math.ceil(-blk_bb[0] - 1e-6) + blk_bb[2]
                    eff_h = math.ceil(-blk_bb[1] - 1e-6) + blk_bb[3]
                    
                    if eff_w > bays_data[b_id]["width"] + 1e-6 or eff_h > bays_data[b_id]["height"] + 1e-6:
                        continue
                        
                    candidates = _candidate_positions(bays_data[b_id]["width"], bays_data[b_id]["height"], oracle.placed_blocks, blk_bb)
                    
                    for cx, cy in candidates:
                        if time.monotonic() > deadline:
                            break
                        entry, exit_t = oracle.find_earliest_slot(bi, cx, cy, oi, search_origin, proc)
                        
                        if entry is not None:
                            if entry < best_entry:
                                best_entry = entry
                                best_placement = (b_id, cx, cy, oi, entry, exit_t)
                            
                            if best_entry <= search_origin + 5:
                                break
                                
                    if best_entry <= search_origin + 5:
                        break
                        
                if best_entry <= search_origin + 5:
                    break
                    
            if best_placement is not None:
                b_id, cx, cy, oi, entry, exit_t = best_placement
                oracle = oracles[b_id]
                shape = shape_cacher.get_shape(bi, oi)
                min_cx = math.ceil(-shape['bbox'][0])
                min_cy = math.ceil(-shape['bbox'][1])
                
                def is_valid(test_x, test_y):
                    test_entry, _ = oracle.find_earliest_slot(bi, test_x, test_y, oi, entry, proc)
                    return test_entry == entry
                    
                steps = 0
                step_x = 0
                step_y = 0
                while steps < (gravity_steps_limit * 2):
                    if time.monotonic() > deadline:
                        break
                    moved = False
                    if step_y < gravity_steps_limit and cy > min_cy and is_valid(cx, cy - 1):
                        cy -= 1
                        step_y += 1
                        moved = True
                    if step_x < gravity_steps_limit and cx > min_cx and is_valid(cx - 1, cy):
                        cx -= 1
                        step_x += 1
                        moved = True
                    if not moved:
                        break
                    steps += 1
                best_placement = (b_id, cx, cy, oi, entry, exit_t)
                
            if best_placement is None:
                # Find a bay and orientation that fits the block dimensions
                fallback_found = False
                for b_id in bays_ordered:
                    if fallback_found: break
                    for oi in range(len(blocks_data[bi]["shape"])):
                        shape = shape_cacher.get_shape(bi, oi)
                        eff_w = math.ceil(-shape['bbox'][0] - 1e-6) + shape['bbox'][2]
                        eff_h = math.ceil(-shape['bbox'][1] - 1e-6) + shape['bbox'][3]
                        if eff_w <= bays_data[b_id]["width"] + 1e-6 and eff_h <= bays_data[b_id]["height"] + 1e-6:
                            oracle = oracles[b_id]
                            cx = max(0, math.ceil(-shape['bbox'][0]))
                            cy = max(0, math.ceil(-shape['bbox'][1]))
                            entry = max(r_time, cp_start)
                            if oracle.placed_blocks:
                                entry = max(entry, max(b['exit_time'] for b in oracle.placed_blocks))
                            best_placement = (b_id, cx, cy, oi, entry, entry + proc)
                            fallback_found = True
                            break
                            
            b_id, cx, cy, oi, entry, exit_t = best_placement
            oracles[b_id].add_block(bi, cx, cy, oi, entry, exit_t)
            
            assignments[bi] = {
                "block_id": bi,
                "bay_id": b_id,
                "x": int(round(cx)),
                "y": int(round(cy)),
                "orient_idx": oi,
                "entry_time": int(round(entry)),
                "exit_time": int(round(exit_t))
            }

    elapsed = time.monotonic() - t_start
    # print(f"[MyAlgo] Placed {n_blocks} blocks in {elapsed:.2f}s total.")
    
    return {"operations": _build_operations(list(assignments.values()))}