import os
import sys
import json
import subprocess
import hashlib
import time

def hash_file(path):
    if not os.path.exists(path): return None
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def get_hashes():
    return {
        "myalgorithm.py": hash_file("ogc2026/baseline/myalgorithm.py"),
        "alns_optimizer.py": hash_file("ogc2026/baseline/alns_optimizer.py"),
        "geometry_oracle.py": hash_file("ogc2026/baseline/geometry_oracle.py"),
        "sequence_packer.py": hash_file("ogc2026/baseline/sequence_packer.py"),
        "hybrid_engine.py": hash_file("ogc2026/baseline/hybrid_engine.py"),
        "micro_sa.py": hash_file("ogc2026/baseline/micro_sa.py"),
        "utils.py": hash_file("ogc2026/baseline/utils.py")
    }

def get_git_info():
    try:
        branch = subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"]).decode().strip()
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode().strip()
        return branch, commit
    except Exception:
        return "unknown", "unknown"

def run_single(branch, commit, instance, seed, timelimit):
    print(f"Running {instance} seed={seed} timelimit={timelimit} on {branch} ({commit})")
    prob_path = f"train/{instance}.json"
    
    script = f"""
import sys
import json
import time
import random
import traceback

sys.path.insert(0, 'ogc2026/baseline')

import myalgorithm
import utils
import numpy as np

random.seed({seed})
np.random.seed({seed})

try:
    with open('{prob_path}') as f:
        prob = json.load(f)
        
    start_time = time.monotonic()
    sol = myalgorithm.algorithm(prob, timelimit={timelimit})
    elapsed = time.monotonic() - start_time
    
    feasible, stage, cost = utils.check_feasibility(prob, sol)
    
    print(json.dumps({{"status": "OK", "feasible": feasible, "stage": stage, "cost": cost, "elapsed": elapsed}}))
    
except Exception as e:
    tb = traceback.format_exc()
    print(json.dumps({{"status": "ERROR", "error": str(e), "traceback": tb}}))
"""
    
    proc = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True)
    
    # Parse last line of stdout as json
    out_lines = [line.strip() for line in proc.stdout.strip().split('\n') if line.strip()]
    result = None
    if out_lines:
        try:
            result = json.loads(out_lines[-1])
        except json.JSONDecodeError:
            pass
            
    out_json = {
        "branch": branch,
        "commit": commit,
        "instance": instance,
        "seed": seed,
        "passed_limit": timelimit,
        "elapsed_seconds": result.get("elapsed", -1) if result and result["status"]=="OK" else -1,
        "feasible": result.get("feasible", False) if result and result["status"]=="OK" else False,
        "stage": result.get("stage", -1) if result and result["status"]=="OK" else -1,
        "objective": result.get("cost", -1) if result and result["status"]=="OK" else -1,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "exception": result.get("error", None) if result and result["status"]=="ERROR" else None,
        "traceback": result.get("traceback", None) if result and result["status"]=="ERROR" else None,
        "solver_file_hashes": get_hashes(),
        "input_hash": hash_file(prob_path),
        "harness_hash": hash_file("tools/run_ab_benchmark.py")
    }
    
    out_filename = f"ab_{branch.replace('/','_')}_{commit}_{instance}_{seed}.json"
    with open(out_filename, "w") as f:
        json.dump(out_json, f, indent=2)
        
    return out_json

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--instances", nargs="+", default=["prob_1", "prob_17", "prob_18"])
    parser.add_argument("--seeds", nargs="+", type=int, default=[42, 43, 44])
    parser.add_argument("--timelimit", type=float, default=60.0)
    args = parser.parse_args()
    
    branch, commit = get_git_info()
    
    results = []
    print(f"Starting A/B test run on branch={branch} commit={commit}")
    for instance in args.instances:
        for seed in args.seeds:
            res = run_single(branch, commit, instance, seed, args.timelimit)
            results.append(res)
            
    print("\\nRaw Table:")
    print("branch | commit | instance | seed | passed_limit | elapsed_seconds | feasible | stage | objective | exception")
    for r in results:
        print(f"{{r['branch']}} | {{r['commit']}} | {{r['instance']}} | {{r['seed']}} | {{r['passed_limit']}} | {{r['elapsed_seconds']:.2f}} | {{r['feasible']}} | {{r['stage']}} | {{r['objective']}} | {{r['exception']}}")
