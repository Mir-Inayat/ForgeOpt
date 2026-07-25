import time
import json
import sys
import os

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import myalgorithm
import alns_optimizer

def run_validation(prob_path, timelimit, prob_name):
    alns_optimizer.n_candidates_evaluated = 0
    alns_optimizer.n_candidates_accepted = 0
    alns_optimizer.n_bays_skipped_fastreject = 0
    alns_optimizer.n_null_mutations = 0

    print(f"\n======================================")
    print(f"--- RUNNING {prob_name} ---")
    
    iters_total = 0
    orig_mutate_sequence = alns_optimizer.ALNSOptimizer.mutate_sequence
    
    def hooked_mutate(self, seq, assigns, cacher):
        nonlocal iters_total
        iters_total += 1
        return orig_mutate_sequence(self, seq, assigns, cacher)
        
    alns_optimizer.ALNSOptimizer.mutate_sequence = hooked_mutate

    with open(prob_path) as f:
        prob = json.load(f)
    
    import random, numpy
    random.seed(42)
    numpy.random.seed(42)
    
    sol = myalgorithm.algorithm(prob, timelimit=timelimit)
    
    alns_optimizer.ALNSOptimizer.mutate_sequence = orig_mutate_sequence
    
    import utils
    feas = utils.check_feasibility(prob, sol)
    print(f"Ckpt-C total: {feas.get('objective')}")
    print(f"Z1: {feas.get('obj1')}, Z2: {feas.get('obj2')}, Z3: {feas.get('obj3')}")
    
    print(f"Iterations (mutate calls): {iters_total}")
    print(f"n_candidates_evaluated: {alns_optimizer.n_candidates_evaluated}")
    print(f"n_candidates_accepted: {alns_optimizer.n_candidates_accepted}")
    print(f"n_null_mutations: {alns_optimizer.n_null_mutations}")
    if iters_total > 0:
        rate = (iters_total - alns_optimizer.n_null_mutations) / iters_total
    else:
        rate = 0.0
    print(f"iteration_success_rate: {rate:.4f}")

if __name__ == '__main__':
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_1.json', 60.0, 'prob_1 (Tier A)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_2.json', 60.0, 'prob_2 (Tier A)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_3.json', 60.0, 'prob_3 (Tier A)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_4.json', 60.0, 'prob_4 (Tier A)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_5.json', 60.0, 'prob_5 (Tier A)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_12.json', 60.0, 'prob_12 (Tier B)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json', 60.0, 'prob_17 (Tier C)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_19.json', 60.0, 'prob_19 (Tier C)')
