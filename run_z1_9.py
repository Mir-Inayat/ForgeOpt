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
import geometry_oracle

# -----------------
# Q4 Hook
# -----------------
orig_get_shape = geometry_oracle.ShapeCacher.get_shape
q4_lookups = 0
q4_hits = 0
q4_misses = 0

def hooked_get_shape(self, block_id, orient_idx):
    global q4_lookups, q4_hits, q4_misses
    q4_lookups += 1
    if block_id in self.cache and orient_idx in self.cache[block_id]:
        q4_hits += 1
    else:
        q4_misses += 1
    return orig_get_shape(self, block_id, orient_idx)

geometry_oracle.ShapeCacher.get_shape = hooked_get_shape

# -----------------
# Q2a Hook
# -----------------
orig_eval = sequence_packer.SequencePacker.evaluate_sequence
eval_calls_total = 0

def hooked_evaluate_sequence(self, sequence, soft_deadline=None):
    global eval_calls_total
    eval_calls_total += 1
    return orig_eval(self, sequence, soft_deadline)

sequence_packer.SequencePacker.evaluate_sequence = hooked_evaluate_sequence

# -----------------
# Q1 / Q2 Hook
# -----------------
orig_optimize = alns_optimizer.ALNSOptimizer.optimize
iters_total = 0

def hooked_optimize(self, time_limit=290.0, initial_sequence=None):
    global iters_total, eval_calls_total
    start_time = time.time()
    soft_deadline = start_time + 115.0 
    cacher = ShapeCacher(self.blocks)
    
    if initial_sequence is not None:
        current_seq = initial_sequence
    else:
        current_seq = self.generate_initial_sequence(cacher)
    
    local_packer = sequence_packer.SequencePacker(self.prob_info, cacher)
    
    # Track extra eval calls during initial eval
    eval_calls_total = 0
    current_score, current_assigns = local_packer.evaluate_sequence(current_seq, soft_deadline=soft_deadline)
    
    if current_score == float('inf'):
        return float('inf'), None
    
    best_seq = list(current_seq)
    best_score = current_score
    best_assigns = current_assigns
    
    T0 = 500000.0
    T_end = 1.0
    alpha = math.pow(T_end / T0, 1.0 / 2000.0) 
    T = T0
    
    iters = 0
    last_iter_time = 0.0
    
    t_destroy = 0.0
    t_repair = 0.0
    t_evaluate = 0.0
    t_accept = 0.0
    t_book = 0.0
    
    loop_start_time = time.time()
    
    while time.time() - start_time < time_limit:
        elapsed = time.time() - start_time
        if iters > 0 and (time_limit - elapsed) < last_iter_time * 1.5:
            break
            
        iter_start = time.time()
        eval_calls_total = 0 # reset for this iter
        
        t0 = time.time()
        d_size = 5
        if self.n_blocks <= 150: d_size = random.randint(8, 15)
        elif self.n_blocks <= 250: d_size = random.randint(5, 10)
        else: d_size = random.randint(3, 6)
            
        if self.use_legacy_selection:
            d_tot = sum(self.destroy_weights)
            d_probs = [w / d_tot for w in self.destroy_weights]
            r = random.random(); cum = 0.0; d_op = 3
            for i, p in enumerate(d_probs):
                cum += p; 
                if r <= cum: d_op = i; break
        else: d_op = self.destroy_bandit.select()
                
        r_op = 0
        if not (self.use_legacy_repair_override and self.n_blocks > 150):
            r_tot = sum(self.repair_weights)
            r_probs = [w / r_tot for w in self.repair_weights]
            r = random.random(); cum = 0.0; r_op = 1
            for i, p in enumerate(r_probs):
                cum += p; 
                if r <= cum: r_op = i; break

        if self.n_blocks >= 250 and r_op == 1: r_op = 0
                
        if d_op == 0: new_seq, ripped = self.destroy_worst_tardiness(current_seq, current_assigns, n=d_size)
        elif d_op == 1: new_seq, ripped = self.destroy_worst_bay_imbalance(current_seq, current_assigns, n=d_size)
        elif d_op == 2: new_seq, ripped = self.destroy_random_slice(current_seq, n=d_size)
        elif d_op == 3: new_seq, ripped = self.destroy_spatial_cluster(current_seq, current_assigns, n=d_size)
        else: new_seq, ripped = alns_optimizer.alns_slack_shift_destroy(current_seq, current_assigns, d_size, self, self._bandit_rng)
        t_destroy += (time.time() - t0)
        
        t0 = time.time()
        if r_op == 0 or (self.use_legacy_repair_override and self.n_blocks > 150): final_seq = self.repair_greedy_insertion(new_seq, ripped, cacher)
        elif r_op == 1: final_seq = self.repair_regret_2_insertion(new_seq, ripped, cacher)
        else: final_seq = alns_optimizer.alns_slack_pack_repair(new_seq, ripped, cacher, self, self._bandit_rng, current_assigns)
        t_repair += (time.time() - t0)
        
        t0 = time.time()
        new_score, new_assigns = local_packer.evaluate_sequence(final_seq, soft_deadline=soft_deadline)
        t_evaluate += (time.time() - t0)
        
        last_iter_time = time.time() - iter_start
        
        t0 = time.time()
        if iters == 1 and last_iter_time > 0:
            estimated_iters = max(5, int(time_limit / last_iter_time))
            alpha = math.pow(T_end / T0, 1.0 / estimated_iters)
        self.destroy_uses[d_op] += 1
        self.repair_uses[r_op] += 1
        t_book += (time.time() - t0)
        
        if new_score < float('inf'):
            delta = new_score - current_score
            
            t0 = time.time()
            if delta < 0: accepted = True
            else: accepted = random.random() < math.exp(-delta / T)
            t_accept += (time.time() - t0)
            
            t0 = time.time()
            if self.use_legacy_selection:
                if delta < 0: self.destroy_scores[d_op] += 1.5; self.repair_scores[r_op] += 1.5
                elif accepted: self.destroy_scores[d_op] += 0.5; self.repair_scores[r_op] += 0.5
                else: self.destroy_scores[d_op] -= 0.1; self.repair_scores[r_op] -= 0.1
                if iters % 10 == 0 and iters > 0:
                    for i in range(4):
                        if self.destroy_uses[i] > 0: self.destroy_weights[i] = max(0.1, self.destroy_weights[i] * 0.9 + 0.1 * (self.destroy_scores[i] / self.destroy_uses[i]))
                    for i in range(2):
                        if self.repair_uses[i] > 0: self.repair_weights[i] = max(0.1, self.repair_weights[i] * 0.9 + 0.1 * (self.repair_scores[i] / self.repair_uses[i]))
            else:
                from alns_bandit import compute_reward
                r = compute_reward(prev_score=current_score, new_score=new_score, global_best=best_score, accepted=accepted, iter_seconds=last_iter_time, time_normalize=self.bandit_time_normalize)
                self.destroy_bandit.update(d_op, r)
                self.repair_bandit.update(r_op, r)
            t_book += (time.time() - t0)
            
            if accepted:
                current_seq = final_seq
                current_score = new_score
                current_assigns = new_assigns
                
                if current_score < best_score:
                    best_score = current_score
                    best_seq = list(current_seq)
                    best_assigns = current_assigns
                    
                    t0 = time.time()
                    pol_score, pol_seq, pol_assigns = self.local_search_polish(best_seq, local_packer)
                    if pol_score < best_score:
                        best_score = pol_score
                        best_seq = pol_seq
                        best_assigns = pol_assigns
                        current_score = pol_score
                        current_seq = pol_seq
                        current_assigns = pol_assigns
                    t_book += (time.time() - t0)
                        
        T = max(T_end, T * alpha)
        iters += 1
        
    loop_end_time = time.time()
    t_total_loop = loop_end_time - loop_start_time
    t_other = t_total_loop - (t_destroy + t_repair + t_evaluate + t_accept + t_book)
    iters_total = iters
    
    print("\n--- Q1: TIMERS ---")
    print(f"Total iterations completed: {iters}")
    print(f"Total ALNS loop wall-clock (excl hybrid): {t_total_loop:.3f}s")
    print(f"t_destroy: {t_destroy:.3f}s")
    print(f"t_repair: {t_repair:.3f}s")
    print(f"t_evaluate: {t_evaluate:.3f}s")
    print(f"t_accept: {t_accept:.3f}s")
    print(f"t_bookkeeping: {t_book:.3f}s")
    print(f"t_other: {t_other:.3f}s")
    
    # Q2a check inside loop? We captured `eval_calls_total` at end of loop!
    print(f"\n--- Q2a: SequencePacker Hot-Path Check ---")
    print(f"eval_calls_total on LAST iteration: {eval_calls_total}")
    # Wait, the prompt says "Count how many times SequencePacker.pack() or equivalent is called PER ALNS iteration"
    # It will print the count from the final iteration
    
    # For Q2b, let's time a single evaluate_sequence locally 5 times.
    print(f"\n--- Q2b: Q2b Isolated Timing ---")
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        local_packer.evaluate_sequence(best_seq)
        times.append(time.perf_counter() - t0)
    print(f"min: {min(times):.3f}s, median: {statistics.median(times):.3f}s, max: {max(times):.3f}s")
    
    return best_score, best_assigns

alns_optimizer.ALNSOptimizer.optimize = hooked_optimize

if __name__ == '__main__':
    with open('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json') as f:
        prob = json.load(f)
    
    # Run Q1, Q2a, Q3, Q4 simultaneously in one run
    print("Running probe for 60s...")
    # myalgorithm sets seed to 42 since we patched it
    myalgorithm.algorithm(prob, timelimit=60.0)
    
    print(f"\n--- Q4a: ShapeCacher Post-Patch-2 Behavior ---")
    print(f"Total cache lookups: {q4_lookups}")
    print(f"Cache hits: {q4_hits}")
    print(f"Cache misses: {q4_misses}")
