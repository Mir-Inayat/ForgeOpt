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
    alns_optimizer.n_null_mutations = 0
    alns_optimizer.n_candidates_pre_cap = 0
    alns_optimizer.n_candidates_post_cap = 0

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
    
    n_blocks = len(prob["blocks"])
    
    sol = myalgorithm.algorithm(prob, timelimit=timelimit)
    
    alns_optimizer.ALNSOptimizer.mutate_sequence = orig_mutate_sequence
    
    import utils
    feas = utils.check_feasibility(prob, sol)
    score = feas.get('objective')
    
    print(f"Ckpt-C total: {score}")
    print(f"Iterations (mutate calls): {iters_total}")
    print(f"n_candidates_pre_cap total: {alns_optimizer.n_candidates_pre_cap}")
    print(f"n_candidates_post_cap total: {alns_optimizer.n_candidates_post_cap}")
    print(f"n_null_mutations: {alns_optimizer.n_null_mutations}")
    
    # Extract K
    cap = alns_optimizer._slack_pack_candidate_cap(n_blocks)
    k_used = "None" if cap is None else str(cap)
    
    res = {
        'instance': prob_name.split()[0],
        'tier': 'Tier A' if n_blocks <= 150 else ('Tier B' if n_blocks <= 250 else 'Tier C'),
        'k_used': k_used,
        'n_pre': alns_optimizer.n_candidates_pre_cap,
        'n_post': alns_optimizer.n_candidates_post_cap,
        'iters': iters_total,
        'score': score,
        'nulls': alns_optimizer.n_null_mutations
    }
    return res

if __name__ == '__main__':
    results = []
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_1.json', 60.0, 'prob_1'))
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_2.json', 60.0, 'prob_2'))
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_3.json', 60.0, 'prob_3'))
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_4.json', 60.0, 'prob_4'))
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_5.json', 60.0, 'prob_5'))
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_12.json', 60.0, 'prob_12'))
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json', 60.0, 'prob_17'))
    results.append(run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_19.json', 60.0, 'prob_19'))
    
    baselines = {
        'prob_1': {'score': 110745, 'name': 'Z1.7'},
        'prob_2': {'score': 62192, 'name': 'Z1.7'},
        'prob_3': {'score': 143394, 'name': 'Z1.7'},
        'prob_4': {'score': 359440, 'name': 'Z1.7'},
        'prob_5': {'score': 223675, 'name': 'Z1.7'},
        'prob_12': {'score': 544208, 'name': 'Z1.14'},
        'prob_17': {'score': 5064572, 'name': 'Z1.14'},
        'prob_19': {'score': 6386796, 'name': 'Z1.14'},
    }
    
    print("\n\n")
    print("| Instance | Tier | K used | n_cand_pre_cap total | n_cand_post_cap total | iterations | Ckpt-C score | Baseline | Delta % |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in results:
        base = baselines[r['instance']]['score']
        basename = baselines[r['instance']]['name']
        delta_pct = ((r['score'] - base) / base * 100) if r['score'] is not None else float('nan')
        print(f"| {r['instance']} | {r['tier']} | {r['k_used']} | {r['n_pre']} | {r['n_post']} | {r['iters']} | {r['score']} | {base} ({basename}) | {delta_pct:+.2f}% |")
