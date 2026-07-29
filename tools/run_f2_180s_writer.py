#!/usr/bin/env python3
"""F2 Longer Budget Test (180s)
Tests if Island Model overhead diminishes at higher time budgets."""
import os
import sys

# We can reuse the run_f2_matrix.py logic but point it to just prob_13 and prob_16 at 180s
script_template = """import json, os, sys, subprocess, tempfile, shutil, zipfile, time, platform, hashlib
from run_f2_matrix import run_isolated

def main():
    zip_path = "solution_f2.zip"
    if not os.path.exists(zip_path):
        print(f"Missing {zip_path}")
        return
        
    all_runs = []
    # 180s test for the most volatile proxies
    for s in [42, 43, 44]:
        for p in ["train/prob_13.json", "train/prob_16.json"]:
            all_runs.append((p, 180, s))
            
    out_dir = "diagnostics/z1_31_f2_180s"
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"Starting F2 180s Matrix: {len(all_runs)} runs across 3 modes = {len(all_runs)*3} total runs")
    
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
            
            with open(os.path.join(out_dir, "f2_180s_raw.json"), "w") as f:
                json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()
"""

with open("tools/run_f2_180s.py", "w") as f:
    f.write(script_template)
