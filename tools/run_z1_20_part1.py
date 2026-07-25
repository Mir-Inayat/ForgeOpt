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
    
    alns_optimizer.Z1_14_BASELINE_MODE = False
    
    print(f"\n==================== RUNNING {prob_name} ====================")
    try:
        sol = myalgorithm.algorithm(prob, timelimit=60.0)
        
        comp = utils.check_feasibility(prob, sol)
        if not comp.get('feasible', False):
            score = None
        else:
            score = comp['objective']
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        score = None
        
    return {
        'instance': prob_name,
        'final_obj': score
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
with open('C:/Users/inayat/Desktop/HardestChallenge/diagnostics/z1_20_part1_smoke.json', 'w') as f:
    json.dump(results, f, indent=4)
    
print("\n" + "="*80)
print("=== PART 1 SMOKE TEST TABLE ===")
print(f"{'Instance':<10} | {'final_obj':<12} | {'delta_%':<10}")
for r in results:
    score = f"{r['final_obj']:.1f}" if r['final_obj'] is not None else "None"
    delta = f"{r['delta_%']:.2f}%" if r['delta_%'] is not None else "NaN"
    print(f"{r['instance']:<10} | {score:<12} | {delta:<10}")
