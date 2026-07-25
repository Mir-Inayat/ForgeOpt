import json
import sys
import os
import random
import numpy as np

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import myalgorithm
import utils

def run_smoke(prob_path, timelimit, prob_name):
    print(f"--- RUNNING {prob_name} ---")
    random.seed(42)
    np.random.seed(42)
    with open(prob_path) as f:
        prob = json.load(f)
    
    sol = myalgorithm.algorithm(prob, timelimit=timelimit)
    res = utils.check_feasibility(prob, sol)
    print(f"Feasible: {res['feasible']}, Stage: {res.get('stage')}")
    print(f"Score for {prob_name}: {res['objective']}")

if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else 'all'
    
    if target in ('1', 'all'):
        run_smoke('C:/Users/inayat/Desktop/HardestChallenge/train/prob_1.json', 60.0, 'prob_1 (Tier A)')
    if target in ('17', 'all'):
        run_smoke('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json', 60.0, 'prob_17 (Tier C)')
    if target in ('18', 'all'):
        run_smoke('C:/Users/inayat/Desktop/HardestChallenge/train/prob_18.json', 60.0, 'prob_18 (Tier C)')

