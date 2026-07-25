import json
import sys
import os
import time

# Ensure we import the baseline modules
sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import utils
import myalgorithm

def run_instance(prob_id):
    with open(f'C:/Users/inayat/Desktop/HardestChallenge/train/prob_{prob_id}.json') as f:
        prob = json.load(f)
    
    print(f"--- Running prob_{prob_id} ---")
    start_t = time.time()
    
    # Run algorithm
    sol = myalgorithm.algorithm(prob, timelimit=60.0)
    
    elapsed = time.time() - start_t
    print(f"Elapsed: {elapsed:.2f}s")
    
    if not sol or 'operations' not in sol:
        print("FAILED: No valid solution returned!")
        return None
        
    # Independent Ckpt C verification
    feas = utils.check_feasibility(prob, sol)
    if feas['feasible']:
        print(f"Ckpt C (verified): {feas['objective']} (Z1={feas['obj1']}, Z2={feas['obj2']}, Z3={feas['obj3']})")
        return feas['objective']
    else:
        print(f"Ckpt C (verified): INFEASIBLE (Stage {feas['stage']}, {feas.get('violations', [])[:2]})")
        return None

if __name__ == '__main__':
    for p in [17, 18, 19, 5, 12]:
        run_instance(p)
