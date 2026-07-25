import json
import sys
import os

sys.path.insert(0, os.path.abspath('ogc2026/baseline'))

import macro_fusion
import hybrid_engine
import utils

def main():
    prob_path = 'train/prob_17.json'
    with open(prob_path, 'r') as f:
        prob_info = json.load(f)
        
    n_before = len(prob_info["blocks"])
    print(f"Blocks before fusion: {n_before}")
    
    macro_prob, fusion_map = macro_fusion.fuse_blocks(prob_info, target_n=150)
    n_after = len(macro_prob["blocks"])
    print(f"Blocks after fusion:  {n_after}")
    
    print("Running Hybrid Engine on Macro Problem...")
    # Get a feasible schedule for the macro problem
    macro_sol = hybrid_engine.algorithm(macro_prob, timelimit=15.0)
    
    print("Checking feasibility of Macro Solution on Macro Problem...")
    feas_macro = utils.check_feasibility(macro_prob, macro_sol)
    print(f"Macro Feasible: {feas_macro['feasible']}")
    
    if not feas_macro['feasible']:
        print(f"Failed at stage: {feas_macro.get('stage')}")
        print(f"Error: {feas_macro.get('error')}")
        return

    print("Unpacking Macro Solution...")
    unpacked_sol = macro_fusion.unpack_blocks(macro_sol, fusion_map)
    
    print("Checking feasibility of Unpacked Solution on Original Problem...")
    feas_orig = utils.check_feasibility(prob_info, unpacked_sol)
    print(f"Original Feasible: {feas_orig['feasible']}")
    
    if not feas_orig['feasible']:
        print(f"Failed at stage: {feas_orig.get('stage')}")
        print(f"Error: {feas_orig.get('error')}")
    else:
        print("SUCCESS! Unpacked coordinates map perfectly without overlaps.")

if __name__ == '__main__':
    main()
