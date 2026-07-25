import json
import time
import sys
import os
import random
import numpy as np

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge'))
import myalgorithm
import alns_optimizer
import geometry_oracle

baselines = {
    'prob_1': 110745,
    'prob_2': 62192,
    'prob_3': 143394,
    'prob_4': 359440,
    'prob_5': 223675,
    'prob_12': 544208,
    'prob_17': 5064572,
    'prob_18': 3881062,
    'prob_19': 6386796
}

instances = ['prob_1', 'prob_2', 'prob_3', 'prob_4', 'prob_5', 'prob_12', 'prob_17', 'prob_18', 'prob_19']

def run_instance(prob_name):
    prob_path = f'C:/Users/inayat/Desktop/HardestChallenge/train/{prob_name}.json'
    with open(prob_path) as f:
        prob = json.load(f)
        
    random.seed(42)
    np.random.seed(42)
    
    first_three_rng = [random.random() for _ in range(3)]
    
    alns_optimizer.Z1_14_BASELINE_MODE = False
    alns_optimizer.n_null_mutations = 0
    
    geometry_oracle.n_horizon_scan_calls = 0
    geometry_oracle.n_horizon_returned_none = 0
    geometry_oracle.n_horizon_returned_slot = 0
    geometry_oracle.sum_returned_entry_minus_D = 0.0
    
    print(f"\n==================== RUNNING {prob_name} ====================")
    try:
        sol = myalgorithm.algorithm(prob, timelimit=60.0)
        
        iters = alns_optimizer.ALNSOptimizer.last_run_iters if hasattr(alns_optimizer.ALNSOptimizer, 'last_run_iters') else 0
        best_iter = alns_optimizer.ALNSOptimizer.last_run_best_iter if hasattr(alns_optimizer.ALNSOptimizer, 'last_run_best_iter') else 0
        
        # We need to extract the actual ALNS iterations from the printouts or add them.
        import utils
        comp = utils.check_feasibility(prob, sol)
        if comp is None or comp.get('feasible', False) == False:
            # Wait, check_feasibility returns a dict with 'Total', 'Z1', 'Z2', 'Z3'
            # Let's just use it properly
            pass
            
        comp = utils.check_feasibility(prob, sol)
        if not comp.get('feasible', False):
            score, Z1, Z2, Z3 = None, None, None, None
        else:
            score, Z1, Z2, Z3 = comp['objective'], comp['obj1'], comp['obj2'], comp['obj3']
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        score, Z1, Z2, Z3 = None, None, None, None
        iters, best_iter = 0, 0
        
    calls = geometry_oracle.n_horizon_scan_calls
    ret_none = geometry_oracle.n_horizon_returned_none
    ret_slot = geometry_oracle.n_horizon_returned_slot
    sum_diff = geometry_oracle.sum_returned_entry_minus_D
    
    mean_diff = (sum_diff / ret_slot) if ret_slot > 0 else 0.0
    n_null = alns_optimizer.n_null_mutations
    
    return {
        'instance': prob_name,
        'final_obj': score,
        'Z1': Z1, 'Z2': Z2, 'Z3': Z3,
        'iters': iters, 'best_iter': best_iter,
        'calls': calls, 'ret_none': ret_none, 'ret_slot': ret_slot,
        'mean_diff': mean_diff, 'n_null': n_null,
        'rng': first_three_rng
    }

results = []
for inst in instances:
    res = run_instance(inst)
    results.append(res)
    
print("\n" + "="*80)
print("=== D3. SWEEP RESULTS TABLE ===")
print(f"{'Instance':<10} | {'final_obj':<12} | {'Z1':<8} | {'Z2':<8} | {'Z3':<10} | {'iters':<6} | {'calls':<6} | {'ret_none':<9} | {'ret_slot':<9} | {'mean_diff':<10} | {'n_null':<7} | rng")
for r in results:
    score = f"{r['final_obj']:.1f}" if r['final_obj'] is not None else "None"
    z1 = f"{r['Z1']:.1f}" if r['Z1'] is not None else "None"
    z2 = f"{r['Z2']:.1f}" if r['Z2'] is not None else "None"
    z3 = f"{r['Z3']:.1f}" if r['Z3'] is not None else "None"
    calls = r['calls']
    rnone = r['ret_none']
    rslot = r['ret_slot']
    mdiff = f"{r['mean_diff']:.2f}"
    nnull = r['n_null']
    rng_str = f"[{r['rng'][0]:.2f}, ...]"
    print(f"{r['instance']:<10} | {score:<12} | {z1:<8} | {z2:<8} | {z3:<10} | {r['iters']:<6} | {calls:<6} | {rnone:<9} | {rslot:<9} | {mdiff:<10} | {nnull:<7} | {rng_str}")

print("\n=== D4. DELTA VS BASELINE TABLE ===")
print(f"{'Instance':<10} | {'Baseline':<12} | {'final_obj':<12} | {'Delta_Obj':<12} | {'Delta_%':<10}")
for r in results:
    base = baselines[r['instance']]
    if r['final_obj'] is not None:
        delta = r['final_obj'] - base
        delta_pct = (delta / base) * 100
        print(f"{r['instance']:<10} | {base:<12} | {r['final_obj']:<12.1f} | {delta:<12.1f} | {delta_pct:+.2f}%")
    else:
        print(f"{r['instance']:<10} | {base:<12} | None         | None         | NaN")
