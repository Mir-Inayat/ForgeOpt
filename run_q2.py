import json
import sys
import os
import time
import math
import random

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import utils
import myalgorithm
import alns_optimizer
from geometry_oracle import ShapeCacher
import sequence_packer

orig_optimize = alns_optimizer.ALNSOptimizer.optimize

def hooked_optimize(self, time_limit=290.0, initial_sequence=None):
    start_time = time.time()
    soft_deadline = start_time + 115.0 # Very generous soft deadline
    cacher = ShapeCacher(self.blocks)
    
    if initial_sequence is not None:
        current_seq = initial_sequence
    else:
        current_seq = self.generate_initial_sequence(cacher)
    
    local_packer = sequence_packer.SequencePacker(self.prob_info, cacher)
    current_score, current_assigns = local_packer.evaluate_sequence(current_seq, soft_deadline=soft_deadline)
    
    # If initial evaluation timed out, bail immediately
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
    
    cnt_accepted = 0
    cnt_improving = 0
    cnt_best_updates = 0
    
    while time.time() - start_time < time_limit:
        elapsed = time.time() - start_time
        if iters > 0 and (time_limit - elapsed) < last_iter_time * 1.5:
            break
            
        iter_start = time.time()
        new_seq, d_op, r_op = self.mutate_sequence(current_seq, current_assigns, cacher)
        new_score, new_assigns = local_packer.evaluate_sequence(new_seq, soft_deadline=soft_deadline)
        last_iter_time = time.time() - iter_start
        
        if iters == 1 and last_iter_time > 0:
            estimated_iters = max(5, int(time_limit / last_iter_time))
            alpha = math.pow(T_end / T0, 1.0 / estimated_iters)
        
        self.destroy_uses[d_op] += 1
        self.repair_uses[r_op] += 1
        
        if new_score < float('inf'):
            delta = new_score - current_score
            
            # Decide SA acceptance ONCE
            if delta < 0:
                accepted = True
                cnt_improving += 1
            else:
                accepted = random.random() < math.exp(-delta / T)
                
            # Update legacy scores if needed
            if self.use_legacy_selection:
                if delta < 0:
                    self.destroy_scores[d_op] += 1.5
                    self.repair_scores[r_op] += 1.5
                elif accepted:
                    self.destroy_scores[d_op] += 0.5
                    self.repair_scores[r_op] += 0.5
                else:
                    self.destroy_scores[d_op] -= 0.1
                    self.repair_scores[r_op] -= 0.1
                    
                # Update legacy weights periodically
                if iters % 10 == 0 and iters > 0:
                    for i in range(4):
                        if self.destroy_uses[i] > 0:
                            self.destroy_weights[i] = max(0.1, self.destroy_weights[i] * 0.9 + 0.1 * (self.destroy_scores[i] / self.destroy_uses[i]))
                    for i in range(2):
                        if self.repair_uses[i] > 0:
                            self.repair_weights[i] = max(0.1, self.repair_weights[i] * 0.9 + 0.1 * (self.repair_scores[i] / self.repair_uses[i]))
            else:
                # === T3: Bandit reward ===
                from alns_bandit import compute_reward
                r = compute_reward(
                    prev_score=current_score,
                    new_score=new_score,
                    global_best=best_score,
                    accepted=accepted,
                    iter_seconds=last_iter_time,
                    time_normalize=self.bandit_time_normalize,
                )
                self.destroy_bandit.update(d_op, r)
                self.repair_bandit.update(r_op, r)

                # Telemetry
                if self._bandit_trace_fh is not None:
                    import json
                    self._bandit_trace_fh.write(json.dumps({
                        "iter": iters,
                        "d_op": d_op, "r_op": r_op,
                        "delta": delta, "accepted": accepted,
                        "reward": r,
                        "iter_seconds": last_iter_time,
                        "current_score": current_score,
                        "new_score": new_score,
                        "best_score": best_score,
                        "T": T,
                        "repair_Q": list(self.repair_bandit.Q),
                    }) + "\n")
            
            if accepted:
                cnt_accepted += 1
                current_seq = new_seq
                current_score = new_score
                current_assigns = new_assigns
                
                if current_score < best_score:
                    cnt_best_updates += 1
                    best_score = current_score
                    best_seq = list(current_seq)
                    best_assigns = current_assigns
                    
                    # Local Search Polish on new best
                    pol_score, pol_seq, pol_assigns = self.local_search_polish(best_seq, local_packer)
                    if pol_score < best_score:
                        best_score = pol_score
                        best_seq = pol_seq
                        best_assigns = pol_assigns
                        current_score = pol_score
                        current_seq = pol_seq
                        current_assigns = pol_assigns
                        
        T = max(T_end, T * alpha)
        iters += 1
        
    if self._bandit_trace_fh is not None:
        self._bandit_trace_fh.close()
        
    print(f"--- Q2b RESULTS ---")
    print(f"Total iterations completed within budget: {iters}")
    print(f"Total accepted moves: {cnt_accepted}")
    print(f"Total improving moves (delta < 0 on portal-weighted objective): {cnt_improving}")
    print(f"Best-solution updates: {cnt_best_updates}")
    
    return best_score, best_assigns

alns_optimizer.ALNSOptimizer.optimize = hooked_optimize

if __name__ == '__main__':
    with open('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json') as f:
        prob = json.load(f)
    
    myalgorithm.algorithm(prob, timelimit=60.0)
