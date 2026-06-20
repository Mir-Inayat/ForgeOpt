import sys
import os
import time
import math
import json
from collections import defaultdict
import concurrent.futures
from shapely.affinity import translate
from shapely.prepared import prep

sys.path.append(os.path.join(os.path.dirname(__file__), 'ogc2026', 'baseline'))
try:
    from geometry_oracle import ShapeCacher, GeometryOracle
except ImportError:
    from geometry_oracle import ShapeCacher, GeometryOracle

def validate_group(bay_id, active_blocks, prob_info, cacher):
    bay_w = prob_info['bays'][bay_id]['width']
    bay_h = prob_info['bays'][bay_id]['height']
    
    def get_area(b_id):
        shape = cacher.get_shape(b_id, 0)['bbox']
        return (shape[2] - shape[0]) * (shape[3] - shape[1])
        
    sorted_blocks = sorted(active_blocks, key=lambda x: (x[1], -get_area(x[0])))
    
    placed_bboxes = []
    placed_polys = []
    processed_blocks = []
    
    for b_id, start_day in sorted_blocks:
        processed_blocks.append((b_id, start_day))
        placed = False
        num_orients = len(prob_info['blocks'][b_id]['shape'])
        
        for oi in range(num_orients):
            shape = cacher.get_shape(b_id, oi)
            blk_bb = shape['bbox']
            
            if math.ceil(blk_bb[2] - blk_bb[0]) > bay_w + 1e-6 or math.ceil(blk_bb[3] - blk_bb[1]) > bay_h + 1e-6:
                continue
                
            candidates = set()
            candidates.add((max(0, math.ceil(-blk_bb[0])), max(0, math.ceil(-blk_bb[1]))))
            for p_bb in placed_bboxes:
                x_right = math.ceil(p_bb[2] - blk_bb[0])
                y_top = math.ceil(p_bb[3] - blk_bb[1])
                candidates.add((x_right, y_top))
                candidates.add((max(0, math.ceil(-blk_bb[0])), y_top))
                candidates.add((x_right, max(0, math.ceil(-blk_bb[1]))))
                
            valid_candidates = []
            for cx, cy in candidates:
                if cx + blk_bb[2] <= bay_w + 1e-6 and cy + blk_bb[3] <= bay_h + 1e-6:
                    valid_candidates.append((cx, cy))
            valid_candidates.sort(key=lambda p: p[0] + p[1])
            valid_candidates = valid_candidates[:40]  # Optimization: cap candidates
            
            for cx, cy in valid_candidates:
                my_min_x, my_max_x = cx + blk_bb[0], cx + blk_bb[2]
                my_min_y, my_max_y = cy + blk_bb[1], cy + blk_bb[3]
                
                my_translated_polys = []
                for p in shape['polygons']:
                    if p:
                        my_translated_polys.append(translate(p, xoff=cx, yoff=cy))
                    else:
                        my_translated_polys.append(None)
                        
                conflict = False
                for i, p_bb in enumerate(placed_bboxes):
                    if my_min_x >= p_bb[2] - 1e-6 or my_max_x <= p_bb[0] + 1e-6: continue
                    if my_min_y >= p_bb[3] - 1e-6 or my_max_y <= p_bb[1] + 1e-6: continue
                    
                    poly_conflict = False
                    for k, mp in enumerate(my_translated_polys):
                        if mp is None: continue
                        for j, pp in enumerate(placed_polys[i]):
                            if pp is None: continue
                            if k == j:
                                if pp.intersects(mp) and not pp.touches(mp):
                                    poly_conflict = True
                                    break
                        if poly_conflict: break
                    if poly_conflict:
                        conflict = True
                        break
                        
                if not conflict:
                    placed = True
                    placed_bboxes.append((my_min_x, my_min_y, my_max_x, my_max_y))
                    placed_polys.append([prep(p) if p else None for p in my_translated_polys])
                    break
            if placed:
                break
                
        if not placed:
            return False, processed_blocks
            
    return True, []

def extract_iis(bay_id, active_blocks, prob_info, cacher):
    current_set = list(active_blocks)
    i = 0
    while i < len(current_set):
        test_block = current_set[i]
        remaining = current_set[:i] + current_set[i+1:]
        is_feas, failed_subset = validate_group(bay_id, remaining, prob_info, cacher)
        if not is_feas:
            # We can aggressively shrink to the subset that failed!
            current_set = failed_subset
            # Reset i because the set shrank drastically
            i = 0
        else:
            i += 1
    return [b_id for b_id, _ in current_set]

def evaluate_schedule(proposed_schedule, prob_info, cacher):
    block_times = {}
    bay_starts = defaultdict(set)
    for b_id, bay_id, start_day in proposed_schedule:
        end_time = start_day + prob_info['blocks'][b_id]['processing_time']
        block_times[b_id] = (bay_id, start_day, end_time)
        bay_starts[bay_id].add(start_day)
        
    cuts = []
    all_feasible = True
    
    for bay_id, days in bay_starts.items():
        for day in days:
            active_blocks = []
            for b_id, (b_bay, b_start, b_end) in block_times.items():
                if b_bay == bay_id and b_start <= day < b_end:
                    active_blocks.append((b_id, b_start))
                    
            if len(active_blocks) <= 1:
                continue
                
            is_feasible, failed_subset = validate_group(bay_id, active_blocks, prob_info, cacher)
            if not is_feasible:
                all_feasible = False
                # Pass the aggressively smaller failed_subset to the IIS extractor!
                iis_ids = extract_iis(bay_id, failed_subset, prob_info, cacher)
                if len(iis_ids) > 1:
                    cuts.append([iis_ids, bay_id, day])
                
    if all_feasible:
        return True, []
    else:
        return False, cuts

if __name__ == '__main__':
    if os.path.exists('train2/prob_40.json'):
        prob_path = 'train2/prob_40.json'
    else:
        prob_path = '../../train2/prob_40.json'
        
    with open(prob_path, 'r') as f:
        prob_info = json.load(f)
        
    cacher = ShapeCacher(prob_info['blocks'])
    print("Testing Benders Sub-Problem & Conflict Miner (GeometryOracle Physics)...")
    
    impossible_schedule = []
    test_blocks = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] 
    failed_bay = 0
    failed_day = 10
    for b in test_blocks:
        impossible_schedule.append((b, failed_bay, failed_day))
        
    t0 = time.time()
    feasible, cuts = evaluate_schedule(impossible_schedule, prob_info, cacher)
    t1 = time.time()
    
    print(f"Feasible: {feasible}")
    print(f"Time taken: {t1-t0:.4f} seconds")
    if not feasible and cuts:
        print(f"Extracted Cuts: {cuts}")
