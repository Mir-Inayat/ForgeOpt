import subprocess
import time
import json
import sys
import os

def run_test(prob_name, limit):
    print(f"\n--- Testing {prob_name} with {limit}s limit ---")
    start = time.monotonic()
    
    prob_path = f"C:/Users/inayat/Desktop/HardestChallenge/train/{prob_name}.json"
    
    # We will spawn a Python process that runs the solver and exits
    script = f"""
import sys
import time
sys.path.insert(0, 'C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline')
import myalgorithm
import utils
import json

with open('{prob_path}') as f:
    prob = json.load(f)

import time
t0 = time.monotonic()
sol = myalgorithm.algorithm(prob, timelimit={limit})
t1 = time.monotonic()
solver_elapsed = t1 - t0

res = utils.check_feasibility(prob, sol)
if not res.get('feasible'):
    print('INFEASIBLE')
    sys.exit(1)
print(f'FEASIBLE')
print(f'SOLVER_ELAPSED:{{solver_elapsed}}')
sys.exit(0)
"""
    cmd = [sys.executable, "-c", script]
    
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=limit + 5.0)
    except subprocess.TimeoutExpired:
        elapsed = time.monotonic() - start
        print(f"[{prob_name} @ {limit}s] FAILED: TimeoutExpired after {elapsed:.2f}s")
        return False
        
    elapsed = time.monotonic() - start
    
    print(proc.stdout)
    if proc.stderr:
        print("STDERR:")
        print(proc.stderr)
        
    if proc.returncode != 0:
        print(f"[{prob_name} @ {limit}s] FAILED: exit code {proc.returncode}")
        return False
        
    if "FEASIBLE" not in proc.stdout:
        print(f"[{prob_name} @ {limit}s] FAILED: Solution is INFEASIBLE")
        return False
        
    solver_elapsed = None
    for line in proc.stdout.splitlines():
        if line.startswith("SOLVER_ELAPSED:"):
            solver_elapsed = float(line.split(":")[1])
            break
            
    if solver_elapsed is None:
        print(f"[{prob_name} @ {limit}s] FAILED: Could not read SOLVER_ELAPSED")
        return False
        
    if solver_elapsed > limit + 0.75:
        print(f"[{prob_name} @ {limit}s] FAILED: Solver Elapsed {solver_elapsed:.2f}s exceeds limit {limit}s + 0.75s")
        return False
        
    print(f"[{prob_name} @ {limit}s] PASSED: solver elapsed {solver_elapsed:.2f}s (limit {limit}s), FEASIBLE: True")
    return True

if __name__ == "__main__":
    tests = [
        ("prob_1", 5),
        ("prob_1", 10),
        ("prob_1", 15),
        ("prob_1", 30),
        ("prob_1", 60),
        ("prob_17", 10),
        ("prob_17", 30),
        ("prob_17", 60),
        ("prob_18", 10),
        ("prob_18", 30),
        ("prob_18", 60)
    ]
    
    all_passed = True
    for prob, limit in tests:
        if not run_test(prob, limit):
            all_passed = False
            break
            
    if all_passed:
        print("\nALL DEADLINE TESTS PASSED.")
        sys.exit(0)
    else:
        print("\nDEADLINE TESTS FAILED.")
        sys.exit(1)
