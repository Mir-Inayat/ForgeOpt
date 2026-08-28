import time
import json
import math
import numpy as np
import sys
sys.path.insert(0, 'ogc2026/baseline')
import geometry_oracle, sequence_packer, utils

class FastPlacedBlock:
    __slots__ = ['block_id', 'x', 'y', 'entry_time', 'exit_time', 'min_x', 'max_x', 'min_y', 'max_y', 'w', 'h', 'prepared_polys', 'layer_bboxes', 'is_rect']
    def __init__(self, block_id, x, y, entry_time, exit_time, bbox, polys_translated, layer_bboxes, is_rect):
        self.block_id = block_id
        self.x = x
        self.y = y
        self.entry_time = entry_time
        self.exit_time = exit_time
        self.min_x = x + bbox[0]
        self.min_y = y + bbox[1]
        self.max_x = x + bbox[2]
        self.max_y = y + bbox[3]
        self.w = bbox[2] - bbox[0]
        self.h = bbox[3] - bbox[1]
        self.layer_bboxes = layer_bboxes
        self.is_rect = is_rect
        from shapely.prepared import prep
        self.prepared_polys = [prep(p) if p is not None else None for p in polys_translated]

class FastSequencePacker:
    def __init__(self, prob_info, shape_cacher):
        self.prob_info = prob_info
        self.shape_cacher = shape_cacher
        self.blocks_data = prob_info["blocks"]
        self.bays_data = prob_info["bays"]
        self.n_bays = len(self.bays_data)
        
        self.w1 = float(prob_info.get("weights", {}).get("w1", 1.0))
        self.w2 = float(prob_info.get("weights", {}).get("w2", 1.0))
        self.w3 = float(prob_info.get("weights", {}).get("w3", 1.0))
        
        bay_areas = [b["width"] * b["height"] for b in self.bays_data]
        avg_area = sum(bay_areas) / self.n_bays
        self.u_factors = [avg_area / a for a in bay_areas]

        self._sub_dd_lookup = {}
        for block_id, blk in enumerate(self.blocks_data):
            sub_dds = blk.get("sub_block_due_dates")
            if sub_dds is not None:
                self._sub_dd_lookup[block_id] = sub_dds
        
        # Pre-allocated Flat NumPy arrays per bay (max 350 blocks per bay)
        self.last_evaluated_sequence = []
        self.bay_placed_blocks = [[] for _ in range(self.n_bays)]
        self.bay_bboxes = [np.zeros((350, 6), dtype=np.float64) for _ in range(self.n_bays)]
        self.bay_counts = [0] * self.n_bays
        self.bay_loads = [0.0] * self.n_bays
        self.obj1 = 0.0
        self.obj3 = 0.0
        self.assignments = []
        self.history = []

    def _snapshot(self):
        return {
            'bay_placed_blocks': [list(b) for b in self.bay_placed_blocks],
            'bay_counts': list(self.bay_counts),
            'bay_loads': list(self.bay_loads),
            'obj1': self.obj1,
            'obj3': self.obj3,
            'assignments': list(self.assignments)
        }

    def _get_candidate_corners(self, bay_id, placed_blocks, blk_bb):
        bay_w = self.bays_data[bay_id]["width"]
        bay_h = self.bays_data[bay_id]["height"]
        lx0, ly0, lx1, ly1 = blk_bb
        
        min_cx = math.ceil(max(0.0, -lx0) - 1e-6)
        min_cy = math.ceil(max(0.0, -ly0) - 1e-6)
        
        valid_cxs = {min_cx}
        valid_cys = {min_cy}
        
        for pb in placed_blocks:
            px = math.ceil(pb.max_x - lx0 - 1e-6)
            if px + lx0 >= -1e-6 and px + lx1 <= bay_w + 1e-6:
                valid_cxs.add(px)
            py = math.ceil(pb.max_y - ly0 - 1e-6)
            if py + ly0 >= -1e-6 and py + ly1 <= bay_h + 1e-6:
                valid_cys.add(py)
                
        candidates = [(cx, cy) for cx in valid_cxs for cy in valid_cys if cx + lx1 <= bay_w + 1e-6 and cy + ly1 <= bay_h + 1e-6]
        candidates.sort(key=lambda p: (p[0] + lx0) + (p[1] + ly0))
        if len(self.blocks_data) > 200:
            return candidates[:35]
        return candidates

    def _get_conflicts_vectorized(self, cx, cy, shape, bay_id, r_time):
        cnt = self.bay_counts[bay_id]
        if cnt == 0:
            return {}
            
        bbox_arr = self.bay_bboxes[bay_id][:cnt]
        
        my_min_x = cx + shape['bbox'][0]
        my_min_y = cy + shape['bbox'][1]
        my_max_x = cx + shape['bbox'][2]
        my_max_y = cy + shape['bbox'][3]
        
        # NumPy Vectorized AABB + Temporal Filter
        mask = (
            (bbox_arr[:, 5] > r_time) &
            (bbox_arr[:, 0] < my_max_x - 1e-6) &
            (bbox_arr[:, 2] > my_min_x + 1e-6) &
            (bbox_arr[:, 1] < my_max_y - 1e-6) &
            (bbox_arr[:, 3] > my_min_y + 1e-6)
        )
        
        candidate_indices = np.nonzero(mask)[0]
        if len(candidate_indices) == 0:
            return {}
            
        conflicts = {}
        placed_blocks = self.bay_placed_blocks[bay_id]
        shape_polys = shape['polygons']
        layer_bboxes = shape.get('layer_bboxes', [None] * len(shape_polys))
        is_rect = shape.get('is_rect', [False] * len(shape_polys))
        
        from shapely import affinity
        my_polys = [None] * len(shape_polys)
        
        for idx in candidate_indices:
            E = placed_blocks[idx]
            
            for k, pN_untrans in enumerate(shape_polys):
                if pN_untrans is None:
                    continue
                    
                n_b_u = layer_bboxes[k]
                if n_b_u is None:
                    continue
                n_b_0 = n_b_u[0] + cx
                n_b_1 = n_b_u[1] + cy
                n_b_2 = n_b_u[2] + cx
                n_b_3 = n_b_u[3] + cy
                
                for j, pE_prep in enumerate(E.prepared_polys):
                    if pE_prep is None:
                        continue
                    e_b = E.layer_bboxes[j]
                    if e_b is None:
                        continue
                        
                    if n_b_0 >= e_b[2] - 1e-6 or n_b_2 <= e_b[0] + 1e-6:
                        continue
                    if n_b_1 >= e_b[3] - 1e-6 or n_b_3 <= e_b[1] + 1e-6:
                        continue
                        
                    if is_rect[k] and E.is_rect[j]:
                        if idx not in conflicts:
                            conflicts[idx] = []
                        conflicts[idx].append((k, j))
                        continue
                        
                    if my_polys[k] is None:
                        my_polys[k] = affinity.translate(pN_untrans, xoff=cx, yoff=cy)
                    pN = my_polys[k]
                    if pE_prep.intersects(pN):
                        if idx not in conflicts:
                            conflicts[idx] = []
                        conflicts[idx].append((k, j))
                        
        return conflicts

    def evaluate_sequence(self, sequence, soft_deadline=None):
        k = 0
        for i in range(min(len(sequence), len(self.last_evaluated_sequence))):
            if sequence[i] == self.last_evaluated_sequence[i]:
                k += 1
            else:
                break
                
        if k == len(sequence) and k == len(self.last_evaluated_sequence):
            return self.w1 * self.obj1 + self.w2 * self._get_obj2() + self.w3 * self.obj3, self.assignments

        if k < len(self.history):
            state = self.history[k]
            self.bay_placed_blocks = [list(b) for b in state['bay_placed_blocks']]
            self.bay_counts = list(state['bay_counts'])
            self.bay_loads = list(state['bay_loads'])
            self.obj1 = state['obj1']
            self.obj3 = state['obj3']
            self.assignments = list(state['assignments'])
            self.history = self.history[:k]
        elif k == len(self.history) and len(self.history) > 0:
            pass
        else:
            self.bay_placed_blocks = [[] for _ in range(self.n_bays)]
            self.bay_counts = [0] * self.n_bays
            self.bay_loads = [0.0] * self.n_bays
            self.obj1 = 0.0
            self.obj3 = 0.0
            self.assignments = []
            self.history = []
            k = 0
            
        self.last_evaluated_sequence = list(sequence)
        
        from shapely import affinity
        for i in range(k, len(sequence)):
            self.history.append(self._snapshot())
            seq_entry = sequence[i]
            block_id, bay_id, orient_idx = seq_entry[:3]
            
            blk = self.blocks_data[block_id]
            shape = self.shape_cacher.get_shape(block_id, orient_idx)
            blk_bb = shape['bbox']
            eff_w = math.ceil(max(0.0, -blk_bb[0]) - 1e-6) + blk_bb[2]
            eff_h = math.ceil(max(0.0, -blk_bb[1]) - 1e-6) + blk_bb[3]
            
            if eff_w > self.bays_data[bay_id]["width"] + 1e-6 or eff_h > self.bays_data[bay_id]["height"] + 1e-6:
                return float('inf'), None
                
            r_time, proc = blk["release_time"], blk["processing_time"]
            
            if len(seq_entry) >= 6:
                # Hard commit: (block_id, bay_id, orient_idx, cx, cy, entry)
                cx, cy, entry = seq_entry[3], seq_entry[4], seq_entry[5]
                best_placement = (cx, cy, entry, entry + proc)
            else:
                placed_blocks = self.bay_placed_blocks[bay_id]
                corners = self._get_candidate_corners(bay_id, placed_blocks, blk_bb)
                best_entry = float('inf')
                best_placement = None
                
                for cx_c, cy_c in corners:
                    conflicts = self._get_conflicts_vectorized(cx_c, cy_c, shape, bay_id, r_time)
                    entry_test = r_time
                    
                    while True:
                        exit_t = entry_test + proc
                        pushed = False
                        for idx, overlaps in conflicts.items():
                            E = placed_blocks[idx]
                            E_a, E_e = E.entry_time, E.exit_time
                            
                            if E_e <= entry_test or E_a >= exit_t:
                                continue
                                
                            collide = False
                            if E_a <= entry_test < E_e and any(j >= k for k, j in overlaps):
                                collide = True
                            elif E_a < exit_t <= E_e and any(j >= k for k, j in overlaps):
                                collide = True
                            elif entry_test <= E_a < exit_t and any(k >= j for k, j in overlaps):
                                collide = True
                            elif entry_test < E_e <= exit_t and any(k >= j for k, j in overlaps):
                                collide = True
                            elif max(entry_test, E_a) < min(exit_t, E_e) and any(j == k for k, j in overlaps):
                                collide = True
                                
                            if collide:
                                entry_test = max(entry_test, E_e)
                                pushed = True
                                break
                        if not pushed:
                            break
                            
                    if entry_test < best_entry:
                        best_entry = entry_test
                        best_placement = (cx_c, cy_c, entry_test, entry_test + proc)
                        if best_entry == r_time:
                            break
                            
                if best_placement is None:
                    cx_c, cy_c = math.ceil(max(0.0, -blk_bb[0]) - 1e-6), math.ceil(max(0.0, -blk_bb[1]) - 1e-6)
                    best_placement = (cx_c, cy_c, r_time, r_time + proc)

            cx, cy, entry, exit_t = best_placement
            my_polys = [affinity.translate(p, xoff=cx, yoff=cy) if p is not None else None for p in shape['polygons']]
            
            # Layer translated bboxes
            layer_bboxes = []
            for l_b in shape.get('layer_bboxes', []):
                if l_b is not None:
                    layer_bboxes.append((l_b[0] + cx, l_b[1] + cy, l_b[2] + cx, l_b[3] + cy))
                else:
                    layer_bboxes.append(None)
                    
            new_pb = FastPlacedBlock(
                block_id, cx, cy, entry, exit_t, blk_bb, my_polys, layer_bboxes, shape.get('is_rect', [False]*len(shape['polygons']))
            )
            self.bay_placed_blocks[bay_id].append(new_pb)
            
            # Assign to pre-allocated NumPy array in O(1) with zero allocation
            idx_pos = self.bay_counts[bay_id]
            self.bay_bboxes[bay_id][idx_pos, 0] = new_pb.min_x
            self.bay_bboxes[bay_id][idx_pos, 1] = new_pb.min_y
            self.bay_bboxes[bay_id][idx_pos, 2] = new_pb.max_x
            self.bay_bboxes[bay_id][idx_pos, 3] = new_pb.max_y
            self.bay_bboxes[bay_id][idx_pos, 4] = entry
            self.bay_bboxes[bay_id][idx_pos, 5] = exit_t
            self.bay_counts[bay_id] += 1
            
            self.assignments.append({
                "block_id": block_id, "bay_id": bay_id, "orient_idx": orient_idx,
                "x": cx, "y": cy, "entry_time": entry, "exit_time": exit_t
            })
            
            sub_dds = self._sub_dd_lookup.get(block_id)
            if sub_dds is None:
                self.obj1 += max(0.0, exit_t - blk["due_date"])
            else:
                for dd in sub_dds:
                    self.obj1 += max(0.0, exit_t - dd)
            self.bay_loads[bay_id] += blk["workload"]
            self.obj3 += max(blk["bay_preferences"]) - blk["bay_preferences"][bay_id]

        return self.w1 * self.obj1 + self.w2 * self._get_obj2() + self.w3 * self.obj3, self.assignments

    def _get_obj2(self):
        obj2 = 0.0
        if self.n_bays >= 2:
            obj2 = math.floor(max(abs(self.u_factors[j1] * self.bay_loads[j1] - self.u_factors[j2] * self.bay_loads[j2]) for j1 in range(self.n_bays) for j2 in range(self.n_bays) if j1 != j2))
        return obj2

if __name__ == '__main__':
    with open('hidden_test/prob_3.json') as f:
        prob = json.load(f)

    cacher = geometry_oracle.ShapeCacher(prob['blocks'])
    fast_packer = FastSequencePacker(prob, cacher)

    blocks_with_id = [(i, b) for i, b in enumerate(prob['blocks'])]
    blocks_sorted = sorted(blocks_with_id, key=lambda x: x[1]['due_date'])
    seq = []
    for bi, b in blocks_sorted:
        prefs = b.get('bay_preferences', [0]*len(prob['bays']))
        bays_ordered = sorted(range(len(prob['bays'])), key=lambda x: prefs[x], reverse=True)
        chosen_bay = bays_ordered[0]
        chosen_orient = 0
        found = False
        for bay_id in bays_ordered:
            for oi in range(len(b['shape'])):
                shape = cacher.get_shape(bi, oi)['bbox']
                eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                if eff_w <= prob['bays'][bay_id]['width'] + 1e-6 and eff_h <= prob['bays'][bay_id]['height'] + 1e-6:
                    chosen_bay = bay_id
                    chosen_orient = oi
                    found = True
                    break
            if found:
                break
        seq.append((bi, chosen_bay, chosen_orient))

    t0 = time.perf_counter()
    score1, assigns1 = fast_packer.evaluate_sequence(seq)
    t1 = time.perf_counter()
    print(f"FastSequencePacker Full Time: {t1-t0:.4f}s, Score: {score1}")

    # Mutated sequence (swap at 50)
    mutated_seq = list(seq)
    mutated_seq[50], mutated_seq[51] = mutated_seq[51], mutated_seq[50]

    t2 = time.perf_counter()
    score2, assigns2 = fast_packer.evaluate_sequence(mutated_seq)
    t3 = time.perf_counter()
    print(f"FastSequencePacker Fast-Forward Time (swap at 50): {t3-t2:.4f}s, Score: {score2}")
    
    # Parity check with feasibility checker
    sol1 = {"operations": utils._build_operations(assigns1) if hasattr(utils, '_build_operations') else {}}
    from myalgorithm import _build_operations
    sol1 = {"operations": _build_operations(assigns1)}
    feas = utils.check_feasibility(prob, sol1)
    print("FastSequencePacker Feasibility:", feas.get("feasible"), "Stage:", feas.get("stage"), "Objective:", feas.get("objective"))
    assert feas.get("feasible") == True, "Feasibility violation!"
    assert abs(feas.get("objective") - score1) < 1e-4, f"Score mismatch: {feas.get('objective')} vs {score1}"
    print("ALL ASSERTIONS PASSED! PERFECT PARITY!")
