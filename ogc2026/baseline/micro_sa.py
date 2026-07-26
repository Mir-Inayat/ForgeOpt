import math
import random

def optimize_daily_batch(oracle, batch_items, blocks_data, shape_cacher, bay_data, search_origin, gravity_steps_limit, candidate_func, max_iterations=50, deadline=None):
    b_id = batch_items[0]['bay_id']
    if b_id is None:
        return None 
        
    # We will use simulated annealing parameters
    T = 100.0
    alpha = 0.85
    
    current_state = [{'item': item, 'orient': 0} for item in batch_items]
    
    def perform_gravity_slide(bi, oi, cx, cy, entry, proc):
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
        return cx, cy, entry, entry + proc

    def evaluate_state(state):
        oracle_snapshot = oracle.snapshot_state()
        cost = 0
        assignments = []
        valid = True
        
        for st in state:
            bi = st['item']['block_id']
            oi = st['orient']
            proc = blocks_data[bi]['processing_time']
            
            candidates = candidate_func(bay_data["width"], bay_data["height"], oracle.placed_blocks, shape_cacher.get_shape(bi, oi)['bbox'])
            
            best_entry = float('inf')
            best_cx, best_cy = 0, 0
            for cx, cy in candidates:
                entry, exit_t = oracle.find_earliest_slot(bi, cx, cy, oi, search_origin, proc)
                if entry is not None and entry < best_entry:
                    best_entry = entry
                    best_cx = cx
                    best_cy = cy
                    if best_entry <= search_origin + 5:
                        break
                        
            if best_entry == float('inf'):
                cost += 999999
                valid = False
            else:
                cx, cy, entry, exit_t = perform_gravity_slide(bi, oi, best_cx, best_cy, best_entry, proc)
                oracle.add_block(bi, cx, cy, oi, entry, exit_t)
                cost += max(0, entry - search_origin)
                assignments.append({
                    "block_id": bi,
                    "bay_id": b_id,
                    "x": int(round(cx)),
                    "y": int(round(cy)),
                    "orient_idx": oi,
                    "entry_time": int(round(entry)),
                    "exit_time": int(round(exit_t))
                })
        
        oracle.rollback_to_snapshot(oracle_snapshot)
        return cost, assignments, valid

    best_cost, best_assignments, _ = evaluate_state(current_state)
    current_cost = best_cost
    
    if best_cost <= 5 * len(batch_items):
        return best_assignments, best_cost
        
    import time
    for _ in range(max_iterations):
        if best_cost == 0:
            break
        if deadline is not None and time.monotonic() > deadline:
            break
            
        new_state = [dict(s) for s in current_state]
        if random.random() < 0.6 and len(new_state) > 1:
            idx1, idx2 = random.sample(range(len(new_state)), 2)
            new_state[idx1], new_state[idx2] = new_state[idx2], new_state[idx1]
        else:
            idx = random.randrange(len(new_state))
            bi = new_state[idx]['item']['block_id']
            max_o = len(blocks_data[bi]['shape'])
            if max_o > 1:
                new_state[idx]['orient'] = random.randrange(max_o)
                
        new_cost, new_assignments, valid = evaluate_state(new_state)
        
        if valid:
            if new_cost < best_cost:
                best_cost = new_cost
                best_assignments = new_assignments
                
            if new_cost < current_cost or random.random() < math.exp((current_cost - new_cost) / max(1e-6, T)):
                current_cost = new_cost
                current_state = new_state
                
        T *= alpha
        
    return best_assignments, best_cost
