import json
import sys
import os
import time

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import utils
import myalgorithm
import alns_optimizer
import sequence_packer
from geometry_oracle import ShapeCacher

# Intercept optimize to get constructive Z1
orig_optimize = alns_optimizer.ALNSOptimizer.optimize
constructive_z1_map = {}

def hooked_optimize(self, time_limit=290.0, initial_sequence=None):
    if initial_sequence is not None:
        cacher = ShapeCacher(self.blocks)
        packer = sequence_packer.SequencePacker(self.prob_info, cacher)
        score, assigns = packer.evaluate_sequence(initial_sequence)
        # SequencePacker internally maintains self.obj1 after evaluation
        constructive_z1_map[self.prob_info['name']] = packer.obj1
    else:
        constructive_z1_map[self.prob_info['name']] = "NO_SEQ"
    return orig_optimize(self, time_limit, initial_sequence)

alns_optimizer.ALNSOptimizer.optimize = hooked_optimize

def parse_checkpoints(out_text):
    ckpt_a = "N/A"
    ckpt_b = "N/A"
    for line in out_text.split('\n'):
        if "[CHECKPOINT A] Macro Score:" in line:
            # e.g. [CHECKPOINT A] Macro Score: 5064572.0 (Z1=437.0, Z2=2092, Z3=6155.0)
            ckpt_a = line.split("Macro Score:")[1].strip()
        if "[CHECKPOINT B] Unpacked Score:" in line:
            ckpt_b = line.split("Unpacked Score:")[1].strip()
    return ckpt_a, ckpt_b

def run_instance(prob_id):
    with open(f'C:/Users/inayat/Desktop/HardestChallenge/train/prob_{prob_id}.json') as f:
        prob = json.load(f)
    
    name = prob['name']
    
    # Capture stdout to find checkpoints
    from io import StringIO
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    sol = myalgorithm.algorithm(prob, timelimit=60.0)
    
    sys.stdout = old_stdout
    out_text = captured.getvalue()
    
    ckpt_a, ckpt_b = parse_checkpoints(out_text)
    
    constructive_z1 = constructive_z1_map.get(name, "N/A")
    if name + "_macro" in constructive_z1_map:
        constructive_z1 = constructive_z1_map[name + "_macro"]
    
    if sol and 'operations' in sol:
        feas = utils.check_feasibility(prob, sol)
        if feas['feasible']:
            ckpt_c = f"{feas['objective']} (Z1={feas['obj1']}, Z2={feas['obj2']}, Z3={feas['obj3']})"
        else:
            ckpt_c = f"INFEASIBLE (Stage {feas['stage']})"
    else:
        ckpt_c = "FAILED"
        
    return {
        "prob": prob_id,
        "ckpt_a": ckpt_a,
        "ckpt_b": ckpt_b,
        "ckpt_c": ckpt_c,
        "const_z1": constructive_z1
    }

if __name__ == '__main__':
    results = []
    print("--- Tier A ---")
    for p in [1, 2, 3, 4, 5]:
        res = run_instance(p)
        print(f"Prob {p} done. Const Z1: {res['const_z1']}, Ckpt C: {res['ckpt_c']}")
        results.append(res)
    print("--- Tier B ---")
    for p in [11, 12, 13, 14]:
        res = run_instance(p)
        print(f"Prob {p} done. Const Z1: {res['const_z1']}, Ckpt C: {res['ckpt_c']}")
        results.append(res)
    print("--- Tier C ---")
    for p in [17, 18, 19]:
        res = run_instance(p)
        print(f"Prob {p} done. Const Z1: {res['const_z1']}, Ckpt C: {res['ckpt_c']}")
        results.append(res)
        
    with open('C:/Users/inayat/Desktop/HardestChallenge/rebaseline_results.json', 'w') as f:
        json.dump(results, f, indent=2)
