import os, sys, json, time
sys.path.insert(0, os.path.abspath('ogc2026/baseline'))
import myalgorithm
import utils
import macro_fusion
from alns_optimizer import ALNSOptimizer

myalgorithm.ISLAND_COUNT = 4
instances = ['train/prob_17.json', 'train/prob_18.json', 'train/prob_19.json']

for p in instances:
    print(f'\\n=== {os.path.basename(p)} (Gate Z1.3 Verification) ===')
    with open(p) as f:
        prob = json.load(f)
    
    macro_prob, fusion_map = macro_fusion.fuse_blocks(prob, target_n=150)
    opt = ALNSOptimizer(macro_prob)
    
    # Run ALNS for just 5 seconds to ensure we get a loose, feasible schedule
    score, best_assigns = opt.optimize(time_limit=5)
    macro_sol = {'operations': myalgorithm._build_operations(best_assigns)}
    
    feas_macro = myalgorithm.shadow_evaluate_macro(macro_prob, macro_sol)
    print(f'[CHECKPOINT A] Macro Score: {feas_macro.get("objective")} (Z1={feas_macro.get("obj1")}, Z2={feas_macro.get("obj2")}, Z3={feas_macro.get("obj3")})')
    
    unpacked_sol = macro_fusion.unpack_blocks(macro_sol, fusion_map)
    feas_unpacked = utils.check_feasibility(prob, unpacked_sol)
    print(f'[CHECKPOINT B] Unpacked Score: {feas_unpacked.get("objective")} (Z1={feas_unpacked.get("obj1")}, Z2={feas_unpacked.get("obj2")}, Z3={feas_unpacked.get("obj3")})')
    
    if feas_macro.get('obj1') is not None and feas_unpacked.get('obj1') is not None:
        assert feas_macro.get('obj1') == feas_unpacked.get('obj1'), f'Z1 Mismatch: {feas_macro.get("obj1")} != {feas_unpacked.get("obj1")}'
        assert feas_macro.get('obj3') == feas_unpacked.get('obj3'), f'Z3 Mismatch: {feas_macro.get("obj3")} != {feas_unpacked.get("obj3")}'
        print('ASSERT PASSED: Z3_A == Z3_B AND Z1_A == Z1_B')
    else:
        print('FEASIBILITY FAILED - No metrics to compare')
