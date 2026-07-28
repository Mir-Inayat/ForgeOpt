import math
from shapely import affinity
from shapely.geometry import box
from shapely.strtree import STRtree

class PlacedBlock:
    __slots__ = ['block_id', 'x', 'y', 'entry_time', 'exit_time', 'min_x', 'max_x', 'min_y', 'max_y', 'polys_translated', 'layer_bboxes', 'is_rect', 'w', 'h', 'prepared_polys', 'footprint_box']
    def __init__(self, block_id, x, y, entry_time, exit_time, bbox, polys_translated, layer_bboxes=None, is_rect=None):
        self.block_id = block_id
        self.x = x
        self.y = y
        self.entry_time = entry_time
        self.exit_time = exit_time
        self.min_x = x + bbox[0]
        self.max_x = x + bbox[2]
        self.min_y = y + bbox[1]
        self.max_y = y + bbox[3]
        self.w = bbox[2] - bbox[0]
        self.h = bbox[3] - bbox[1]
        self.polys_translated = polys_translated
        self.footprint_box = box(self.min_x, self.min_y, self.max_x, self.max_y)
        from shapely.prepared import prep
        self.prepared_polys = [prep(p) if p else None for p in polys_translated]
        self.layer_bboxes = [p.bounds if p else None for p in polys_translated]
        self.is_rect = is_rect if is_rect is not None else [False] * len(polys_translated)

class SequencePacker:
    def __init__(self, prob_info, shape_cacher):
        self.prob_info = prob_info
        self.shape_cacher = shape_cacher
        self.blocks_data = prob_info["blocks"]
        self.bays_data = prob_info["bays"]
        self.n_bays = len(self.bays_data)
        
        self.w1 = prob_info.get("weights", {}).get("w1", 1.0)
        self.w2 = prob_info.get("weights", {}).get("w2", 1.0)
        self.w3 = prob_info.get("weights", {}).get("w3", 1.0)
        
        bay_areas = [b["width"] * b["height"] for b in self.bays_data]
        avg_area = sum(bay_areas) / self.n_bays
        self.u_factors = [avg_area / a for a in bay_areas]

        self._sub_dd_lookup = {}
        for block_id, blk in enumerate(self.blocks_data):
            sub_dds = blk.get("sub_block_due_dates")
            if sub_dds is not None:
                self._sub_dd_lookup[block_id] = sub_dds
        
        # State Arrays
        self.last_evaluated_sequence = []
        self.bay_placed_blocks = [[] for _ in range(self.n_bays)]
        self.bay_loads = [0.0] * self.n_bays
        self.bay_trees = [None] * self.n_bays
        self.obj1 = 0.0
        self.obj3 = 0.0
        self.assignments = []
        
        self.history = []

    def _snapshot(self):
        return {
            'bay_placed_blocks': [list(b) for b in self.bay_placed_blocks],
            'bay_loads': list(self.bay_loads),
            'bay_trees': list(self.bay_trees),
            'obj1': self.obj1,
            'obj3': self.obj3,
            'assignments': list(self.assignments)
        }

    def _get_candidate_corners(self, bay_id, placed_blocks, blk_bb):
        bay_w = self.bays_data[bay_id]["width"]
        bay_h = self.bays_data[bay_id]["height"]
        lx0, ly0, lx1, ly1 = blk_bb
        bw, bh = lx1 - lx0, ly1 - ly0
        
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
                
        candidates = [(cx, cy) for cx in valid_cxs for cy in valid_cys]
        candidates.sort(key=lambda p: (p[0] + lx0) + (p[1] + ly0))
        if len(self.blocks_data) > 250:
            return candidates[:20]
        return candidates

    def _get_conflicts(self, cx, cy, shape, bay_id, r_time):
        from solver_profiler import PROFILER
        import os
        PROFILER.inc_counter("geom_get_conflicts_calls")
        my_min_x, my_max_x = cx + shape['bbox'][0], cx + shape['bbox'][2]
        my_min_y, my_max_y = cy + shape['bbox'][1], cy + shape['bbox'][3]
        
        conflicts = {}
        tree = self.bay_trees[bay_id]
        if tree is None: return conflicts
        
        overlapping_indices = tree.query(box(my_min_x, my_min_y, my_max_x, my_max_y))
        
        my_polys = [None] * len(shape['polygons'])
        layer_bboxes = shape.get('layer_bboxes', [None] * len(shape['polygons']))
        is_rect = shape.get('is_rect', [False] * len(shape['polygons']))
        
        for idx in overlapping_indices:
            E = self.bay_placed_blocks[bay_id][idx]
            if E.exit_time <= r_time: continue # AABB Fast Pre-filter Temporally
            
            for k, pN_untrans in enumerate(shape['polygons']):
                if not pN_untrans: continue
                
                n_b_u = layer_bboxes[k] if layer_bboxes[k] else pN_untrans.bounds
                if n_b_u is None: continue
                n_b_0 = n_b_u[0] + cx
                n_b_1 = n_b_u[1] + cy
                n_b_2 = n_b_u[2] + cx
                n_b_3 = n_b_u[3] + cy
                
                for j, pE_prep in enumerate(E.prepared_polys):
                    if not pE_prep: continue
                    e_b = E.layer_bboxes[j]
                    
                    if n_b_0 >= e_b[2] - 1e-6 or n_b_2 <= e_b[0] + 1e-6:
                        PROFILER.inc_counter("geom_candidates_rejected_aabb")
                        continue
                    if n_b_1 >= e_b[3] - 1e-6 or n_b_3 <= e_b[1] + 1e-6:
                        PROFILER.inc_counter("geom_candidates_rejected_aabb")
                        continue
                    
                    # Rectangle Fast-Path: if both are rectangles, AABB overlap is exact collision
                    if is_rect[k] and E.is_rect[j]:
                        PROFILER.inc_counter("geom_exact_polygon_accepts")
                        if idx not in conflicts: conflicts[idx] = []
                        conflicts[idx].append((k, j))
                        continue

                    if my_polys[k] is None:
                        my_polys[k] = affinity.translate(pN_untrans, xoff=cx, yoff=cy)
                        
                    pN = my_polys[k]
                    PROFILER.inc_counter("geom_exact_polygon_checks")
                    if pE_prep.intersects(pN):
                        if not pE_prep.touches(pN):
                            PROFILER.inc_counter("geom_exact_polygon_accepts")
                            if idx not in conflicts: conflicts[idx] = []
                            conflicts[idx].append((k, j))

        # Optional Parity Assertion Mode
        if os.environ.get("OGC_GEOMETRY_PARITY") == "1":
            legacy_conflicts = self._get_conflicts_legacy(cx, cy, shape, bay_id, r_time)
            if conflicts != legacy_conflicts:
                mismatch_data = {
                    "cx": cx, "cy": cy,
                    "bay_id": bay_id,
                    "r_time": r_time,
                    "new_conflicts": {str(k): v for k, v in conflicts.items()},
                    "old_conflicts": {str(k): v for k, v in legacy_conflicts.items()}
                }
                import json
                import os
                import time
                out_dir = os.environ.get("OGC_PARITY_DIAG_DIR", "diagnostics/z1_28_geometry_parity")
                os.makedirs(out_dir, exist_ok=True)
                with open(os.path.join(out_dir, f"mismatch_{time.monotonic()}.json"), "w") as f:
                    json.dump(mismatch_data, f, indent=2)
                raise AssertionError(f"PARITY MISMATCH: new={conflicts}, old={legacy_conflicts}")

        return conflicts

    def _get_conflicts_legacy(self, cx, cy, shape, bay_id, r_time):
        my_min_x, my_max_x = cx + shape['bbox'][0], cx + shape['bbox'][2]
        my_min_y, my_max_y = cy + shape['bbox'][1], cy + shape['bbox'][3]
        conflicts = {}
        tree = self.bay_trees[bay_id]
        if tree is None: return conflicts
        overlapping_indices = tree.query(box(my_min_x, my_min_y, my_max_x, my_max_y))
        my_polys = [None] * len(shape['polygons'])
        for idx in overlapping_indices:
            E = self.bay_placed_blocks[bay_id][idx]
            if E.exit_time <= r_time: continue
            for k, pN_untrans in enumerate(shape['polygons']):
                if not pN_untrans: continue
                for j, pE_prep in enumerate(E.prepared_polys):
                    if not pE_prep: continue
                    if my_polys[k] is None:
                        my_polys[k] = affinity.translate(pN_untrans, xoff=cx, yoff=cy)
                    pN = my_polys[k]
                    if pE_prep.intersects(pN):
                        inter = pN.intersection(E.polys_translated[j])
                        if not inter.is_empty and inter.area > 0:
                            if idx not in conflicts: conflicts[idx] = []
                            conflicts[idx].append((k, j))
        return conflicts




    def evaluate_sequence(self, sequence, soft_deadline=None):
        # Find prefix k
        k = 0
        for i in range(min(len(sequence), len(self.last_evaluated_sequence))):
            if sequence[i] == self.last_evaluated_sequence[i]:
                k += 1
            else:
                break
                
        # Rollback to k
        if k == len(sequence) and k == len(self.last_evaluated_sequence):
            return self.w1 * self.obj1 + self.w2 * self._get_obj2() + self.w3 * self.obj3, self.assignments

        if k < len(self.history):
            state = self.history[k]
            self.bay_placed_blocks = [list(b) for b in state['bay_placed_blocks']]
            self.bay_loads = list(state['bay_loads'])
            self.bay_trees = list(state['bay_trees'])
            self.obj1 = state['obj1']
            self.obj3 = state['obj3']
            self.assignments = list(state['assignments'])
            self.history = self.history[:k]
        elif k == len(self.history) and len(self.history) > 0:
            pass # Keep current state
        else:
            self.bay_placed_blocks = [[] for _ in range(self.n_bays)]
            self.bay_loads = [0.0] * self.n_bays
            self.bay_trees = [None] * self.n_bays
            self.obj1 = 0.0
            self.obj3 = 0.0
            self.assignments = []
            self.history = []
            k = 0
            
        self.last_evaluated_sequence = list(sequence)
        
        for i in range(k, len(sequence)):
            self.history.append(self._snapshot())
            seq_entry = sequence[i]
            if len(seq_entry) == 3:
                block_id, bay_id, orient_idx = seq_entry
                is_hard_commit = False
            else:
                block_id, bay_id, orient_idx, cx, cy, entry = seq_entry
                is_hard_commit = True
                
            blk = self.blocks_data[block_id]
            shape = self.shape_cacher.get_shape(block_id, orient_idx)
            blk_bb = shape['bbox']
            bw, bh = blk_bb[2] - blk_bb[0], blk_bb[3] - blk_bb[1]
            
            if bw > self.bays_data[bay_id]["width"] + 1e-6 or bh > self.bays_data[bay_id]["height"] + 1e-6:
                return float('inf'), None
                
            r_time, proc = blk["release_time"], blk["processing_time"]
            
            if is_hard_commit:
                best_placement = (cx, cy, entry, entry + proc)
            else:
                placed_blocks = self.bay_placed_blocks[bay_id]
                corners = self._get_candidate_corners(bay_id, placed_blocks, blk_bb)
                
                best_entry = float('inf')
                best_placement = None
                
                for cx_c, cy_c in corners:
                    conflicts = self._get_conflicts(cx_c, cy_c, shape, bay_id, r_time)
                    entry_test = r_time
                
                    while True:
                        exit_t = entry_test + proc
                        pushed = False
                        for idx, overlaps in conflicts.items():
                            E = placed_blocks[idx]
                            E_a, E_e = E.entry_time, E.exit_time
                            
                            if E_e <= entry_test: continue
                            if E_a >= exit_t: continue
                            
                            collide = False
                            if E_a <= entry_test < E_e and any(j >= k for k, j in overlaps): collide = True
                            elif E_a < exit_t <= E_e and any(j >= k for k, j in overlaps): collide = True
                            elif entry_test <= E_a < exit_t and any(k >= j for k, j in overlaps): collide = True
                            elif entry_test < E_e <= exit_t and any(k >= j for k, j in overlaps): collide = True
                            elif max(entry_test, E_a) < min(exit_t, E_e) and any(j == k for k, j in overlaps): collide = True
                            
                            if collide:
                                entry_test = max(entry_test, E_e)
                                pushed = True
                                break
                        if not pushed:
                            break
                            
                    if entry_test < best_entry:
                        best_entry = entry_test
                        best_placement = (cx_c, cy_c, entry_test, entry_test + proc)
                        if best_entry == r_time: break
                
                if best_placement is None:
                    cx_c, cy_c = math.ceil(max(0.0, -blk_bb[0]) - 1e-6), math.ceil(max(0.0, -blk_bb[1]) - 1e-6)
                    best_placement = (cx_c, cy_c, r_time, r_time + proc)

            cx, cy, entry, exit_t = best_placement
            my_polys = [affinity.translate(p, xoff=cx, yoff=cy) if p else None for p in shape['polygons']]
            
            new_pb = PlacedBlock(block_id, cx, cy, entry, exit_t, blk_bb, my_polys, layer_bboxes=shape.get('layer_bboxes'), is_rect=shape.get('is_rect'))
            self.bay_placed_blocks[bay_id].append(new_pb)

            
            # Rebuild STRtree
            boxes = [pb.footprint_box for pb in self.bay_placed_blocks[bay_id]]
            from solver_profiler import PROFILER
            PROFILER.inc_counter("geom_strtree_rebuilds")
            self.bay_trees[bay_id] = STRtree(boxes)
            
            self.assignments.append({"block_id": block_id, "bay_id": bay_id, "orient_idx": orient_idx, "x": cx, "y": cy, "entry_time": entry, "exit_time": exit_t})
            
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
    import json
    import time
    with open('../../train2/prob_36.json', 'r') as f:
        prob_info = json.load(f)
    
    from geometry_oracle import ShapeCacher
    cacher = ShapeCacher(prob_info['blocks'])
    packer = SequencePacker(prob_info, cacher)
    
    # Generate a dummy EDD sequence
    blocks_with_id = [(i, b) for i, b in enumerate(prob_info['blocks'])]
    blocks_sorted = sorted(blocks_with_id, key=lambda x: x[1]['due_date'])
    dummy_seq = []
    for bi, b in blocks_sorted:
        prefs = b.get('bay_preferences', [0]*len(prob_info['bays']))
        bays_ordered = sorted(range(len(prob_info['bays'])), key=lambda x: prefs[x], reverse=True)
        chosen_bay = bays_ordered[0]
        chosen_orient = 0
        found = False
        for bay_id in bays_ordered:
            for oi in range(len(b['shape'])):
                shape = cacher.get_shape(bi, oi)['bbox']
                eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                if eff_w <= prob_info['bays'][bay_id]['width'] + 1e-6 and eff_h <= prob_info['bays'][bay_id]['height'] + 1e-6:
                    chosen_bay = bay_id
                    chosen_orient = oi
                    found = True
                    break
            if found: break
        dummy_seq.append((bi, chosen_bay, chosen_orient))
        
    t0 = time.time()
    score1, _ = packer.evaluate_sequence(dummy_seq)
    t1 = time.time()
    
    print(f'Full Sequence Evaluation Time: {t1-t0:.4f}s')
    
    # Mutate index 200
    import copy
    mutated_seq = copy.deepcopy(dummy_seq)
    # Just swap two elements after 200
    mutated_seq[200], mutated_seq[201] = mutated_seq[201], mutated_seq[200]
    
    t2 = time.time()
    score2, _ = packer.evaluate_sequence(mutated_seq)
    t3 = time.time()
    print(f'Fast-Forward Sequence Evaluation Time (Mutated at 200): {t3-t2:.4f}s')
    print(f'Original Score: {score1}, Mutated Score: {score2}')

if __name__ == '__main__':
    import cProfile
    cProfile.run('packer.evaluate_sequence(mutated_seq)', 'profile_results')
    import pstats
    p = pstats.Stats('profile_results')
    p.strip_dirs().sort_stats('cumtime').print_stats(15)
