import time
import json
import sys
import os

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import myalgorithm
import alns_optimizer

def run_validation(prob_path, timelimit, prob_name):
    # We will hook alns_slack_pack_repair to measure time and calls
    slack_calls = 0
    t_slack_total = 0.0
    orig_slack = alns_optimizer.alns_slack_pack_repair
    
    def hooked_slack(*args, **kwargs):
        nonlocal slack_calls, t_slack_total
        slack_calls += 1
        t0 = time.time()
        res = orig_slack(*args, **kwargs)
        t_slack_total += (time.time() - t0)
        return res
    
    alns_optimizer.alns_slack_pack_repair = hooked_slack
    
    # We'll hook mutate_sequence to count ALNS iterations and total repair time
    iters_total = 0
    t_repair_total = 0.0
    orig_mutate_sequence = alns_optimizer.ALNSOptimizer.mutate_sequence
    
    def hooked_mutate(self, seq, assigns, cacher):
        nonlocal iters_total, t_repair_total
        iters_total += 1
        t0 = time.time()
        res = orig_mutate_sequence(self, seq, assigns, cacher)
        t_repair_total += (time.time() - t0)
        return res
        
    alns_optimizer.ALNSOptimizer.mutate_sequence = hooked_mutate
    alns_optimizer.n_bays_skipped_fastreject = 0

    print(f"\n--- RUNNING {prob_name} ---")
    with open(prob_path) as f:
        prob = json.load(f)
    
    import random, numpy
    random.seed(42)
    numpy.random.seed(42)
    
    myalgorithm.algorithm(prob, timelimit=timelimit)
    
    print(f"Iterations (mutate calls): {iters_total}")
    print(f"t_repair (cumulative): {t_repair_total:.3f}s")
    print(f"alns_slack_pack_repair cumulative time: {t_slack_total:.3f}s")
    print(f"alns_slack_pack_repair call count: {slack_calls}")
    print(f"n_bays_skipped_fastreject: {alns_optimizer.n_bays_skipped_fastreject}")
    
    alns_optimizer.alns_slack_pack_repair = orig_slack
    alns_optimizer.ALNSOptimizer.mutate_sequence = orig_mutate_sequence

if __name__ == '__main__':
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json', 60.0, 'prob_17 (Tier C)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_18.json', 60.0, 'prob_18 (Tier C)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_19.json', 60.0, 'prob_19 (Tier C)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_12.json', 60.0, 'prob_12 (Tier B)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_5.json', 60.0, 'prob_5 (Tier A)')
