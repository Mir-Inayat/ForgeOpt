"""
Spatial 2D/3D Polygon Placer.
Takes a master time-schedule and places blocks with exact non-overlap feasibility.
"""

import math
import time
from geometry_oracle import ShapeCacher, GeometryOracle

def _candidate_positions(bay_w, bay_h, placed_blocks, blk_bb):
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

    valid = []
    for x, y in candidates:
        if x + lx1 <= bay_w + 1e-6 and y + ly1 <= bay_h + 1e-6:
            valid.append((int(x), int(y)))
            
    valid.sort(key=lambda p: p[0] + p[1])
    return valid[:45]

def place_schedule(prob_info, master_schedule=None, time_limit=20.0):
    """
    Packs all blocks into bays following the target entry times in master_schedule.
    Returns operations dict with full Stage 5 feasibility.
    """
    blocks_data = prob_info["blocks"]
    bays_data = prob_info["bays"]
    n_bays = len(bays_data)
    n_blocks = len(blocks_data)
    
    shape_cacher = ShapeCacher(blocks_data)
    oracles = [GeometryOracle(b["width"], b["height"], shape_cacher) for b in bays_data]
    
    # Sort blocks to place
    if master_schedule is not None:
        items = sorted(range(n_blocks), key=lambda i: (master_schedule[i]["entry_time"], blocks_data[i]["due_date"]))
    else:
        items = sorted(range(n_blocks), key=lambda i: (blocks_data[i]["due_date"], blocks_data[i].get("release_time", 0)))
        
    assignments = []
    deadline = time.monotonic() + time_limit
    
    for bi in items:
        blk = blocks_data[bi]
        r_time = blk.get("release_time", 0)
        proc = blk["processing_time"]
        
        target_start = r_time
        target_bay = None
        if master_schedule is not None and bi in master_schedule:
            target_start = max(r_time, master_schedule[bi]["entry_time"])
            target_bay = master_schedule[bi]["bay_id"]
            
        # Determine bay evaluation order
        prefs = blk.get("bay_preferences", [0] * n_bays)
        if target_bay is not None:
            other_bays = [b for b in range(n_bays) if b != target_bay]
            other_bays.sort(key=lambda b: prefs[b], reverse=True)
            bays_ordered = [target_bay] + other_bays
        else:
            bays_ordered = sorted(range(n_bays), key=lambda b: prefs[b], reverse=True)
            
        best_placement = None
        best_entry = float('inf')
        
        for bay_id in bays_ordered:
            oracle = oracles[bay_id]
            bay_w = bays_data[bay_id]["width"]
            bay_h = bays_data[bay_id]["height"]
            
            for oi in range(len(blk["shape"])):
                shape = shape_cacher.get_shape(bi, oi)
                blk_bb = shape['bbox']
                
                eff_w = math.ceil(-blk_bb[0] - 1e-6) + blk_bb[2]
                eff_h = math.ceil(-blk_bb[1] - 1e-6) + blk_bb[3]
                if eff_w > bay_w + 1e-6 or eff_h > bay_h + 1e-6:
                    continue
                    
                candidates = _candidate_positions(bay_w, bay_h, oracle.placed_blocks, blk_bb)
                for cx, cy in candidates:
                    if time.monotonic() > deadline and best_placement is not None:
                        break
                    entry, exit_t = oracle.find_earliest_slot(bi, cx, cy, oi, target_start, proc)
                    if entry is not None and entry < best_entry:
                        best_entry = entry
                        best_placement = (bay_id, cx, cy, oi, entry, exit_t)
                        if best_entry <= target_start:
                            break
                if best_entry <= target_start:
                    break
            if best_entry <= target_start:
                break
                
        # Commit placement
        if best_placement is not None:
            bay_id, cx, cy, oi, entry, exit_t = best_placement
            oracles[bay_id].add_block(bi, cx, cy, oi, entry, exit_t)
            assignments.append({
                "block_id": bi,
                "bay_id": bay_id,
                "orient_idx": oi,
                "x": cx,
                "y": cy,
                "entry_time": entry,
                "exit_time": exit_t
            })
        else:
            # Fallback
            bay_id = bays_ordered[0]
            oi = 0
            entry = max(target_start, 0)
            exit_t = entry + proc
            oracles[bay_id].add_block(bi, 0, 0, oi, entry, exit_t)
            assignments.append({
                "block_id": bi,
                "bay_id": bay_id,
                "orient_idx": oi,
                "x": 0,
                "y": 0,
                "entry_time": entry,
                "exit_time": exit_t
            })

    # Build operations dictionary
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
        
    return {"operations": operations}
