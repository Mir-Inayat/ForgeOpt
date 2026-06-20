import sys
import os
import json
import time
import importlib

def evaluate_version(version_dir, filepath, timelimit=60):
    # Add the specific version folder to the Python path
    sys.path.insert(0, os.path.abspath(version_dir))
    
    # Also add the baseline folder for utils
    baseline_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ogc2026', 'baseline'))
    sys.path.insert(1, baseline_dir)
    
    try:
        from myalgorithm import algorithm
        from utils import check_feasibility
    except ImportError as e:
        print(f"Error importing modules: {e}")
        sys.exit(1)

    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return None

    with open(filepath, 'r') as f:
        prob_info = json.load(f)

    start_time = time.time()
    solution = algorithm(prob_info, timelimit=timelimit)
    elapsed = time.time() - start_time

    result = check_feasibility(prob_info, solution)

    if result["feasible"]:
        print(f"{version_dir} | {os.path.basename(filepath)} | PASS | {elapsed:.2f}s | {result['objective']:.2f} | Z1:{result['obj1']:.2f} | Z2:{result['obj2']:.2f} | Z3:{result['obj3']:.2f}")
    else:
        print(f"{version_dir} | {os.path.basename(filepath)} | FAIL | {elapsed:.2f}s | - | {result['reason']}")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python run_version.py <version_dir> <filepath> [timelimit]")
        sys.exit(1)
        
    v_dir = sys.argv[1]
    fpath = sys.argv[2]
    tlimit = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
    
    evaluate_version(v_dir, fpath, tlimit)
