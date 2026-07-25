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
import utils

baselines = {
    'prob_1': 110745,
    'prob_17': 5064572,
    'prob_18': 3881062
}

instances = ['prob_1', 'prob_17', 'prob_18']

def run_instance(prob_name):
    prob_path = f'C:/Users/inayat/Desktop/HardestChallenge/train/{prob_name}.json'
    with open(prob_path) as f:
        prob = json.load(f)
        
    random.seed(42)
    np.random.seed(42)
    
    # We enforce True here just in case, but it's already True in the module.
    # alns_optimizer.Z1_14_BASELINE_MODE = True
    
    start_time = time.time()
    try:
        sol = myalgorithm.algorithm(prob, timelimit=60.0)
        
        comp = utils.check_feasibility(prob, sol)
        if not comp.get('feasible', False):
            score = None
            z1, z2, z3 = None, None, None
        else:
            score = comp['objective']
            z1, z2, z3 = comp['obj1'], comp['obj2'], comp['obj3']
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        score = None
        z1, z2, z3 = None, None, None
        
    wall = time.time() - start_time
    iters = alns_optimizer.ALNSOptimizer.last_run_iters if hasattr(alns_optimizer.ALNSOptimizer, 'last_run_iters') else 0
        
    return {
        'instance': prob_name,
        'final_obj': score,
        'Z1': z1,
        'Z2': z2,
        'Z3': z3,
        'iters': iters,
        'wall': wall
    }

results = []
for inst in instances:
    res = run_instance(inst)
    if res['final_obj'] is not None:
        delta_pct = (res['final_obj'] - baselines[inst]) / baselines[inst] * 100
    else:
        delta_pct = None
    res['delta_%'] = delta_pct
    results.append(res)
    
os.makedirs('C:/Users/inayat/Desktop/HardestChallenge/diagnostics', exist_ok=True)
with open('C:/Users/inayat/Desktop/HardestChallenge/diagnostics/z1_21_smoke.json', 'w') as f:
    json.dump(results, f, indent=4)
    
print("\n" + "="*100)
print("=== TASK C SMOKE TEST TABLE ===")
print(f"{'Instance':<10} | {'final_obj':<12} | {'Z1':<8} | {'Z2':<8} | {'Z3':<8} | {'iters':<8} | {'wall':<8} | {'delta_%':<10}")
for r in results:
    score = f"{r['final_obj']:.1f}" if r['final_obj'] is not None else "None"
    z1 = f"{r['Z1']:.1f}" if r['Z1'] is not None else "None"
    z2 = f"{r['Z2']:.1f}" if r['Z2'] is not None else "None"
    z3 = f"{r['Z3']:.1f}" if r['Z3'] is not None else "None"
    wall = f"{r['wall']:.2f}s"
    iters = f"{r['iters']}"
    delta = f"{r['delta_%']:.2f}%" if r['delta_%'] is not None else "NaN"
    print(f"{r['instance']:<10} | {score:<12} | {z1:<8} | {z2:<8} | {z3:<8} | {iters:<8} | {wall:<8} | {delta:<10}")
