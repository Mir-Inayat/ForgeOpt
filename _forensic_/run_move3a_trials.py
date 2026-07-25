import sys
import os
import json
import random
import time
import subprocess
import shutil
import csv
import traceback

def setup_scratch():
    scratch_a = '_forensic_/scratch_a_v23_before'
    scratch_b = '_forensic_/scratch_b_move3a'
    
    if os.path.exists(scratch_a): shutil.rmtree(scratch_a)
    if os.path.exists(scratch_b): shutil.rmtree(scratch_b)
    
    shutil.copytree('ogc2026/baseline', scratch_a)
    shutil.copytree('ogc2026/baseline', scratch_b)
    
    shutil.copy('_forensic_/move3a_before_alns_optimizer.py', os.path.join(scratch_a, 'alns_optimizer.py'))
    
    return scratch_a, scratch_b

def main():
    scratch_a, scratch_b = setup_scratch()
    
    csv_path = '_forensic_/move3a_results.csv'
    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['arm', 'trial', 'objective', 'feasible', 'elapsed_time', 'exception_status'])
        
    for arm, d in [('A_V23_Before', scratch_a), ('B_Move3a', scratch_b)]:
        for trial in range(1, 4):
            cmd = [
                sys.executable, '-c',
                f"""
import sys
import os
import json
import random
import time
sys.path.insert(0, os.path.abspath('{d}'))
import myalgorithm
import utils

with open('train/prob_1.json', 'r') as f:
    prob_info = json.load(f)

random.seed(42)

start = time.time()
try:
    sol = myalgorithm.algorithm(prob_info, timelimit=60.0)
    elapsed = time.time() - start
    feas = utils.check_feasibility(prob_info, sol)
    print(json.dumps({{"obj": feas['objective'], "feas": feas['feasible'], "elapsed": elapsed, "exc": "None"}}))
except Exception as e:
    elapsed = time.time() - start
    print(json.dumps({{"obj": None, "feas": False, "elapsed": elapsed, "exc": type(e).__name__}}))
                """
            ]
            print(f"Running {arm} Trial {trial}...")
            proc = subprocess.run(cmd, capture_output=True, text=True)
            try:
                res_line = proc.stdout.strip().split('\n')[-1]
                res = json.loads(res_line)
                with open(csv_path, 'a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow([arm, trial, res['obj'], res['feas'], res['elapsed'], res['exc']])
            except Exception as e:
                with open(csv_path, 'a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow([arm, trial, None, False, -1.0, f"RunError: {e}"])
                print("STDOUT:", proc.stdout)
                print("STDERR:", proc.stderr)

if __name__ == '__main__':
    main()
