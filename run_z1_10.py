import time
import math
import random
import os
import sys
import json
import statistics

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import myalgorithm
import alns_optimizer
from geometry_oracle import ShapeCacher
import sequence_packer
from shapely.strtree import STRtree
from sequence_packer import PlacedBlock
from shapely import affinity

# --- Q1 Instrumentation ---
repair_counts = {0: 0, 1: 0, 2: 0}

orig_mutate_sequence = alns_optimizer.ALNSOptimizer.mutate_sequence
def hooked_mutate_sequence(self, seq, assigns, cacher):
    global repair_counts
    final_seq, d_op, r_op = orig_mutate_sequence(self, seq, assigns, cacher)
    repair_counts[r_op] += 1
    return final_seq, d_op, r_op

alns_optimizer.ALNSOptimizer.mutate_sequence = hooked_mutate_sequence

eval_calls_in_repair = {0: 0, 1: 0, 2: 0}
geom_checks_in_repair = {0: 0, 1: 0, 2: 0}
time_eval_in_repair = {0: 0.0, 1: 0.0, 2: 0.0}

current_repair_op = -1

# Hook repair 0
orig_repair_greedy = alns_optimizer.ALNSOptimizer.repair_greedy_insertion
def hooked_repair_greedy(self, seq, ripped, cacher):
    global current_repair_op; current_repair_op = 0
    t0 = time.time()
    res = orig_repair_greedy(self, seq, ripped, cacher)
    time_eval_in_repair[0] += (time.time() - t0)
    current_repair_op = -1
    return res

alns_optimizer.ALNSOptimizer.repair_greedy_insertion = hooked_repair_greedy

# Hook repair 1
orig_repair_regret = alns_optimizer.ALNSOptimizer.repair_regret_2_insertion
def hooked_repair_regret(self, seq, ripped, cacher):
    global current_repair_op; current_repair_op = 1
    t0 = time.time()
    res = orig_repair_regret(self, seq, ripped, cacher)
    time_eval_in_repair[1] += (time.time() - t0)
    current_repair_op = -1
    return res

alns_optimizer.ALNSOptimizer.repair_regret_2_insertion = hooked_repair_regret

# Hook repair 2
orig_repair_slack = alns_optimizer.alns_slack_pack_repair
def hooked_repair_slack(new_seq, ripped, cacher, state, rnd_state, assigns):
    global current_repair_op; current_repair_op = 2
    t0 = time.time()
    res = orig_repair_slack(new_seq, ripped, cacher, state, rnd_state, assigns)
    time_eval_in_repair[2] += (time.time() - t0)
    current_repair_op = -1
    return res

alns_optimizer.alns_slack_pack_repair = hooked_repair_slack

# --- Q2 / Q3 Instrumentation ---
# Replace SequencePacker.evaluate_sequence
orig_eval_seq = sequence_packer.SequencePacker.evaluate_sequence

# Timers for evaluate_sequence
t_geometry_setup = 0.0
t_placement_loop = 0.0
t_feasibility_checks = 0.0
t_objective_calc = 0.0
t_other = 0.0

total_blocks_placed = 0

tuples_3_count = 0
tuples_6_count = 0
tuples_6_overridden = 0

def hooked_eval_seq(self, sequence, soft_deadline=None):
    global t_geometry_setup, t_placement_loop, t_feasibility_checks, t_objective_calc, t_other
    global total_blocks_placed, tuples_3_count, tuples_6_count, tuples_6_overridden
    global current_repair_op, eval_calls_in_repair, geom_checks_in_repair
    
    if current_repair_op != -1:
        eval_calls_in_repair[current_repair_op] += 1
        
    tt_start = time.time()
    
    # We execute a timed version of evaluate_sequence
    t_other_start = time.time()
    
    k = 0
    for i in range(min(len(sequence), len(self.last_evaluated_sequence))):
        if sequence[i] == self.last_evaluated_sequence[i]: k += 1
        else: break
            
    if k == len(sequence) and k == len(self.last_evaluated_sequence):
        t_other += (time.time() - t_other_start)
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
        pass 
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
    t_other += (time.time() - t_other_start)
    
    for i in range(k, len(sequence)):
        total_blocks_placed += 1
        
        t_geom_start = time.time()
        self.history.append(self._snapshot())
        seq_entry = sequence[i]
        
        if len(seq_entry) == 3:
            block_id, bay_id, orient_idx = seq_entry
            is_hard_commit = False
            tuples_3_count += 1
        else:
            block_id, bay_id, orient_idx, cx, cy, entry = seq_entry
            is_hard_commit = True
            tuples_6_count += 1
            
        blk = self.blocks_data[block_id]
        shape = self.shape_cacher.get_shape(block_id, orient_idx)
        blk_bb = shape['bbox']
        bw, bh = blk_bb[2] - blk_bb[0], blk_bb[3] - blk_bb[1]
        
        if bw > self.bays_data[bay_id]["width"] + 1e-6 or bh > self.bays_data[bay_id]["height"] + 1e-6:
            if is_hard_commit: tuples_6_overridden += 1
            t_geometry_setup += (time.time() - t_geom_start)
            return float('inf'), None
            
        r_time, proc = blk["release_time"], blk["processing_time"]
        t_geometry_setup += (time.time() - t_geom_start)
        
        t_place_start = time.time()
        if is_hard_commit:
            best_placement = (cx, cy, entry, entry + proc)
        else:
            placed_blocks = self.bay_placed_blocks[bay_id]
            corners = self._get_candidate_corners(bay_id, placed_blocks, blk_bb)
            
            best_entry = float('inf')
            best_placement = None
            
            for cx_c, cy_c in corners:
                
                t_feas_start = time.time()
                conflicts = self._get_conflicts(cx_c, cy_c, shape, bay_id, r_time)
                if current_repair_op != -1:
                    geom_checks_in_repair[current_repair_op] += 1
                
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
                        
                t_feasibility_checks += (time.time() - t_feas_start)
                        
                if entry_test < best_entry:
                    best_entry = entry_test
                    best_placement = (cx_c, cy_c, entry_test, entry_test + proc)
                    if best_entry == r_time: break
            
            if best_placement is None:
                cx_c, cy_c = math.ceil(max(0.0, -blk_bb[0]) - 1e-6), math.ceil(max(0.0, -blk_bb[1]) - 1e-6)
                best_placement = (cx_c, cy_c, r_time, r_time + proc)

        cx, cy, entry, exit_t = best_placement
        my_polys = [affinity.translate(p, xoff=cx, yoff=cy) if p else None for p in shape['polygons']]
        
        new_pb = PlacedBlock(block_id, cx, cy, entry, exit_t, blk_bb, my_polys)
        self.bay_placed_blocks[bay_id].append(new_pb)
        
        # Rebuild STRtree
        boxes = [pb.footprint_box for pb in self.bay_placed_blocks[bay_id]]
        self.bay_trees[bay_id] = STRtree(boxes)
        t_placement_loop += (time.time() - t_place_start)
        
        t_obj_start = time.time()
        self.assignments.append({"block_id": block_id, "bay_id": bay_id, "orient_idx": orient_idx, "x": cx, "y": cy, "entry_time": entry, "exit_time": exit_t})
        
        sub_dds = self._sub_dd_lookup.get(block_id)
        if sub_dds is None:
            self.obj1 += max(0.0, exit_t - blk["due_date"])
        else:
            for dd in sub_dds:
                self.obj1 += max(0.0, exit_t - dd)
        self.bay_loads[bay_id] += blk["workload"]
        self.obj3 += max(blk["bay_preferences"]) - blk["bay_preferences"][bay_id]
        t_objective_calc += (time.time() - t_obj_start)

    t_obj_start = time.time()
    res = self.w1 * self.obj1 + self.w2 * self._get_obj2() + self.w3 * self.obj3, self.assignments
    t_objective_calc += (time.time() - t_obj_start)
    return res

sequence_packer.SequencePacker.evaluate_sequence = hooked_eval_seq


if __name__ == '__main__':
    with open('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json') as f:
        prob = json.load(f)
    
    # Run the algo
    print("Running probe for 60s...")
    myalgorithm.algorithm(prob, timelimit=60.0)
    
    print(f"\n--- Q1b/Q1c: Repair Operator Stats ---")
    print(f"repair_greedy_insertion (0): called {repair_counts[0]} times")
    print(f"  - eval_calls_in_repair: {eval_calls_in_repair[0]}")
    print(f"  - geom_checks_in_repair: {geom_checks_in_repair[0]}")
    print(f"  - time_spent_in_repair: {time_eval_in_repair[0]:.3f}s")
    
    print(f"repair_regret_2_insertion (1): called {repair_counts[1]} times")
    print(f"  - eval_calls_in_repair: {eval_calls_in_repair[1]}")
    print(f"  - geom_checks_in_repair: {geom_checks_in_repair[1]}")
    print(f"  - time_spent_in_repair: {time_eval_in_repair[1]:.3f}s")
    
    print(f"alns_slack_pack_repair (2): called {repair_counts[2]} times")
    print(f"  - eval_calls_in_repair: {eval_calls_in_repair[2]}")
    print(f"  - geom_checks_in_repair: {geom_checks_in_repair[2]}")
    print(f"  - time_spent_in_repair: {time_eval_in_repair[2]:.3f}s")
    
    print(f"\n--- Q2: SequencePacker Breakdown ---")
    print(f"t_geometry_setup: {t_geometry_setup:.3f}s")
    print(f"t_placement_loop: {t_placement_loop:.3f}s")
    print(f"t_feasibility_checks: {t_feasibility_checks:.3f}s")
    print(f"t_objective_calc: {t_objective_calc:.3f}s")
    print(f"t_other: {t_other:.3f}s")
    print(f"Total blocks placed: {total_blocks_placed}")
    
    if total_blocks_placed > 0:
        print(f"Est. placement cost per block: {(t_placement_loop) / total_blocks_placed:.5f}s")
        
    print(f"\n--- Q3: R1 6-Tuple Contract Verification ---")
    print(f"3-Tuples received: {tuples_3_count}")
    print(f"6-Tuples received: {tuples_6_count}")
    print(f"6-Tuples overridden: {tuples_6_overridden}")
