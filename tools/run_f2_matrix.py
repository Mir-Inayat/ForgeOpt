#!/usr/bin/env python3
"""Z1.31 Phase F2: Island Model Runner.
Executes F1 Control, F2-2w, and F2-4w candidates using the same artifact
but different WORKER_COUNT environment variables."""
import json
import os
import sys
import subprocess
import time
import hashlib
import tempfile
import shutil
import zipfile
import platform

def sha256_file(path):
    if not os.path.exists(path): return "missing"
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def create_wrapper_script():
    """Returns the code for the external wrapper."""
    return """import sys, json, time, random, os, traceback, hashlib

def sha256_file(path):
    if not os.path.exists(path): return "missing"
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def main():
    if len(sys.argv) < 5:
        sys.exit(1)
        
    artifact_dir = sys.argv[1]
    instance_path = sys.argv[2]
    timelimit = float(sys.argv[3])
    seed = int(sys.argv[4])
    
    # 1. Isolation: Insert artifact dir at front of path
    sys.path.insert(0, artifact_dir)
    
    # 2. Set seeds
    import numpy as np
    random.seed(seed)
    np.random.seed(seed)
    
    # 3. Load input exact bytes
    with open(instance_path, "rb") as f:
        input_bytes = f.read()
    prob = json.loads(input_bytes)
    
    t_start = time.monotonic()
    
    try:
        # 4. Import native myalgorithm
        import myalgorithm
        
        # 5. Call algorithm
        sol = myalgorithm.algorithm(prob, timelimit=timelimit)
        
        t_end = time.monotonic()
        
        # 6. Validate with CURRENT utils
        # Remove artifact_dir to safely import current utils
        sys.path.pop(0)
        import utils
        feas = utils.check_feasibility(prob, sol)
        
        result = {
            "status": "OK",
            "elapsed": t_end - t_start,
            "feasible": feas.get("feasible", False),
            "stage": feas.get("stage", -1),
            "objective": feas.get("objective", -1),
        }
        print("\\n__RESULT__" + json.dumps(result))
        
    except Exception as e:
        t_end = time.monotonic()
        tb = traceback.format_exc()
        result = {
            "status": "EXCEPTION",
            "error": str(e),
            "traceback": tb,
            "elapsed": t_end - t_start
        }
        print("\\n__RESULT__" + json.dumps(result))

if __name__ == "__main__":
    # Must use spawn for multiprocess safety inside the wrapper if needed,
    # but Windows already uses spawn.
    main()
"""

def run_isolated(zip_path, instance_path, timelimit, seed, worker_count):
    temp_dir = tempfile.mkdtemp(prefix="f2_")
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
            
        wrapper_code = create_wrapper_script()
        wrapper_path = os.path.join(temp_dir, "_wrapper.py")
        with open(wrapper_path, "w") as f:
            f.write(wrapper_code)
            
        cmd = [sys.executable, wrapper_path, temp_dir, instance_path, str(timelimit), str(seed)]
        
        env = os.environ.copy()
        if "PYTHONPATH" in env:
            del env["PYTHONPATH"]
        env["WORKER_COUNT"] = str(worker_count)
            
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timelimit + 30)
        
        result = None
        for line in proc.stdout.splitlines():
            if line.startswith("__RESULT__"):
                result = json.loads(line[len("__RESULT__"):])
                break
                
        if not result:
            result = {
                "status": "CRASH",
                "error": "No result output",
                "stderr": proc.stderr[:2000]
            }
            
        result.update({
            "worker_count": worker_count,
            "stdout": proc.stdout if result["status"] != "OK" else ""
        })
        return result
        
    except subprocess.TimeoutExpired:
        return {"status": "TIMEOUT", "elapsed": timelimit + 30, "worker_count": worker_count}
    except Exception as e:
        return {"status": "EXCEPTION", "error": str(e), "worker_count": worker_count}
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def main():
    zip_path = "solution_f2.zip"
    if not os.path.exists(zip_path):
        print(f"Missing {zip_path}")
        return
        
    all_runs = []
    # Bypass check (60s)
    for s in [42, 43, 44]:
        all_runs.append(("train/prob_4.json", 60, s))
            
    # Direct-medium screen (60s)
    for s in [42, 43, 44]:
        for p in ["train/prob_9.json", "train/prob_13.json", "train/prob_14.json", "train/prob_16.json"]:
            all_runs.append((p, 60, s))
            
    out_dir = "diagnostics/z1_31_f2"
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"Starting Phase F2: {len(all_runs)} runs across 3 modes = {len(all_runs)*3} total runs")
    
    results = []
    
    for path, tl, seed in all_runs:
        if not os.path.exists(path):
            continue
            
        instance_name = os.path.basename(path)
        print(f"\\n{'='*60}\\n[ {instance_name} | limit={tl}s | seed={seed} ]\\n{'='*60}")
        
        for name, wc in [("F1_Control", 1), ("F2_2w", 2), ("F2_4w", 4)]:
            print(f"  {name:<12} ... ", end="", flush=True)
            res = run_isolated(zip_path, path, tl, seed, wc)
            
            res["mode"] = name
            res["instance"] = instance_name
            res["timelimit"] = tl
            res["seed"] = seed
            
            if res.get("status") == "OK":
                obj = res.get("objective", -1)
                feas = res.get("feasible", False)
                el = res.get("elapsed", -1)
                print(f"Feas={feas:<5} Obj={obj:<10.0f} Time={el:.1f}s")
            else:
                status = res.get("status")
                err = res.get("error", "")[:50]
                print(f"{status:<15} {err}")
                
            results.append(res)
            
            with open(os.path.join(out_dir, "f2_raw.json"), "w") as f:
                json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()
