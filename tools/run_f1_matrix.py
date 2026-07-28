#!/usr/bin/env python3
"""Z1.30 Phase F1: Tiered Dispatch Runner.
Executes Control and F1 Candidate in isolated directories."""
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
        
        # Collect provenance
        provenance = {}
        for mod_name, mod in sys.modules.items():
            if hasattr(mod, '__file__') and mod.__file__ and artifact_dir in mod.__file__:
                provenance[mod_name] = sha256_file(mod.__file__)
        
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
            "obj1": feas.get("obj1", -1),
            "obj2": feas.get("obj2", -1),
            "obj3": feas.get("obj3", -1),
            "provenance": provenance
        }
        print("\\n__RESULT__" + json.dumps(result))
        
    except Exception as e:
        t_end = time.monotonic()
        tb = traceback.format_exc()
        result = {
            "status": "HISTORICAL_ONLY",
            "error": str(e),
            "traceback": tb,
            "elapsed": t_end - t_start
        }
        print("\\n__RESULT__" + json.dumps(result))

if __name__ == "__main__":
    main()
"""

def run_isolated(zip_path, instance_path, timelimit, seed):
    # 1. Extract ZIP to temporary isolated dir
    temp_dir = tempfile.mkdtemp(prefix="f1_")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
            
        # 2. Write wrapper
        wrapper_code = create_wrapper_script()
        wrapper_path = os.path.join(temp_dir, "_wrapper.py")
        with open(wrapper_path, "w") as f:
            f.write(wrapper_code)
            
        zip_sha = sha256_file(zip_path)
        input_sha = sha256_file(instance_path)
        wrapper_sha = sha256_bytes(wrapper_code.encode())
        
        cmd = [sys.executable, wrapper_path, temp_dir, instance_path, str(timelimit), str(seed)]
        
        # Set environment to avoid pythonpath leaking
        env = os.environ.copy()
        if "PYTHONPATH" in env:
            del env["PYTHONPATH"]
            
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timelimit + 30)
        
        result = None
        for line in proc.stdout.splitlines():
            if line.startswith("__RESULT__"):
                result = json.loads(line[len("__RESULT__"):])
                break
                
        if not result:
            result = {
                "status": "HISTORICAL_ONLY",
                "error": "No result output (possible crash)",
                "stderr": proc.stderr[:2000]
            }
            
        # Add metadata
        result.update({
            "zip_path": zip_path,
            "zip_sha": zip_sha,
            "input_sha": input_sha,
            "wrapper_sha": wrapper_sha,
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "stdout": proc.stdout[:2000] if result["status"] == "HISTORICAL_ONLY" else proc.stdout
        })
        
        return result
        
    except subprocess.TimeoutExpired:
        return {"status": "TIMEOUT", "elapsed": timelimit + 30, "zip_path": zip_path}
    except Exception as e:
        return {"status": "EXCEPTION", "error": str(e), "zip_path": zip_path}
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def main():
    zips = {
        "Control": "solution_current.zip",
        "F1_Candidate": "solution_f1.zip"
    }
    
    # F1 Instance Matrix
    all_runs = []
    # Direct-small control (60s, seeds 42, 43, 44)
    for s in [42, 43, 44]:
        for p in ["train/prob_1.json", "train/prob_2.json", "train/prob_4.json"]:
            all_runs.append((p, 60, s))
            
    # Direct-medium test (60s, seeds 42, 43, 44)
    for s in [42, 43, 44]:
        for p in ["train/prob_9.json", "train/prob_13.json", "train/prob_14.json", "train/prob_16.json"]:
            all_runs.append((p, 60, s))
            
    out_dir = "diagnostics/z1_30_f1"
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"Starting Phase F1: {len(all_runs)} runs across 2 artifacts = {len(all_runs)*2} total runs")
    
    results = []
    
    for path, tl, seed in all_runs:
        if not os.path.exists(path):
            continue
            
        instance_name = os.path.basename(path)
        print(f"\\n{'='*60}\\n[ {instance_name} | limit={tl}s | seed={seed} ]\\n{'='*60}")
        
        for art_name, zip_path in zips.items():
            if not os.path.exists(zip_path):
                print(f"  {art_name:<8} : MISSING ZIP")
                continue
                
            print(f"  {art_name:<12} ... ", end="", flush=True)
            res = run_isolated(zip_path, path, tl, seed)
            
            res["artifact"] = art_name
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
            
            with open(os.path.join(out_dir, "f1_raw.json"), "w") as f:
                json.dump(results, f, indent=2)

    # Generate markdown table
    md = [
        "# F1 Results Table",
        "",
        "| Artifact | Instance | Seed | TL | Feasible | Stage | Objective | Elapsed | Status |",
        "|----------|----------|------|----|----------|-------|-----------|---------|--------|"
    ]
    for r in results:
        art = r.get("artifact", "?")
        inst = r.get("instance", "?")
        sd = r.get("seed", "?")
        tl = r.get("timelimit", "?")
        stat = r.get("status", "?")
        if stat == "OK":
            feas = "Y" if r.get("feasible") else "N"
            stage = r.get("stage", -1)
            obj = f"{r.get('objective', -1):.0f}"
            el = f"{r.get('elapsed', 0):.1f}s"
        else:
            feas, stage, obj, el = "-", "-", "-", "-"
            
        md.append(f"| {art} | {inst} | {sd} | {tl} | {feas} | {stage} | {obj} | {el} | {stat} |")
        
    with open(os.path.join(out_dir, "f1_report.md"), "w") as f:
        f.write("\\n".join(md))
        
    print(f"\\nCompleted. Report saved to {out_dir}/f1_report.md")

if __name__ == "__main__":
    main()
