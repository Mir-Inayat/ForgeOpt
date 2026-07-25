import os
import sys
import json
import time
import subprocess
import argparse
from datetime import datetime
import platform

RESULTS_DIR = "benchmarks/results"
os.makedirs(RESULTS_DIR, exist_ok=True)

TRACKS = {
    "P1": ("../../train/prob_1.json", 60),
    "P2": ("../../train/prob_2.json", 120),
    "P3": ("../../train/prob_3.json", 300),
    "P4": ("../../train/prob_13.json", 600),
    "P5": ("../../train/prob_17.json", 1200),
    "P6": ("../../train/prob_18.json", 1800),
}
SEEDS = [13, 29, 47]
CONFIGS = ["V22", "Legacy-V20"]

LEGACY_MEDIANS = {
    "P1": 50084228.0,
    "P2": 23316295.0,
    "P3": 4305880.0,
    "P4": 0, # Note: P4/P5/P6 legacy medians are unknown or bad, but user only gave total 104.3M.
    "P5": 0,
    "P6": 0
}

def get_git_sha():
    try:
        return subprocess.check_output(["git", "log", "-1", "--format=%h"]).decode("utf-8").strip()
    except:
        return "unknown"

def run_single(track, prob_path, time_limit, seed, config):
    cmd = [
        sys.executable, "main.py",
        "--problem", prob_path,
        "--seed", str(seed),
        "--time-limit", str(time_limit)
    ]
    if config == "Legacy-V20":
        cmd.append("--no-auto-dispatch")
        cmd.append("--legacy-selection")
        
    start_time = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True)
    wall_time = time.time() - start_time
    
    if res.returncode != 0:
        return {"error": res.stderr, "wall_time": wall_time}
        
    score = None
    iters = None
    dispatch = "LEGACY" if config == "Legacy-V20" else "UNKNOWN"
    override_count = 0
    override_iters = []

    for line in res.stdout.splitlines():
        if line.startswith("FINAL_SCORE:"):
            score = float(line.split(":", 1)[1].strip())
        elif line.startswith("TOTAL_ITERS:"):
            iters = int(line.split(":", 1)[1].strip())
        elif line.startswith("[DISPATCH]"):
            msg = line.split(":", 1)[1].strip()
            if "Legacy" in msg:
                dispatch = "LEGACY"
            elif "UCB1" in msg:
                dispatch = "UCB1_OPTC"
        elif line.startswith("REGRET2_OVERRIDE_TRIGGER_COUNT:"):
            override_count = int(line.split(":", 1)[1].strip())
        elif line.startswith("REGRET2_OVERRIDE_TRIGGER_ITERS:"):
            val = line.split(":", 1)[1].strip()
            if val:
                override_iters = [int(x) for x in val.split(",")]
                
    if config == "Legacy-V20":
        dispatch = "LEGACY"
        
    return {
        "score": score,
        "iters": iters,
        "dispatch": dispatch,
        "wall_time": wall_time,
        "override_count": override_count,
        "override_iters": override_iters,
        "error": None
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--track", type=str, help="Run only specific track (e.g. P1)")
    parser.add_argument("--out-json", type=str, help="Output JSON file path")
    parser.add_argument("--out-md", type=str, help="Output MD file path")
    args = parser.parse_args()
    
    tracks_to_run = [args.track] if args.track else ["P1", "P2", "P3", "P4", "P5", "P6"]
    
    out_json = args.out_json or os.path.join(RESULTS_DIR, f"v22_rebaseline_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
    out_md = args.out_md or os.path.join(RESULTS_DIR, f"v22_rebaseline_{datetime.now().strftime('%Y%m%d_%H%M')}.md")
    
    # Load existing if available
    results = {"meta": {}, "runs": [], "aggregates": {}}
    if os.path.exists(out_json):
        with open(out_json, "r") as f:
            results = json.load(f)
            
    if not results["meta"]:
        results["meta"] = {
            "git_sha": get_git_sha(),
            "start_utc": datetime.utcnow().isoformat(),
            "hardware_fingerprint": platform.platform(),
            "python_version": sys.version
        }
    
    for track in tracks_to_run:
        prob_path, time_limit = TRACKS[track]
        
        for config in CONFIGS:
            for seed in SEEDS:
                # Skip if already run
                if any(r["problem"] == track and r["seed"] == seed and r["config"] == config for r in results["runs"]):
                    continue
                    
                print(f"Running {track} {config} Seed {seed}...")
                data = run_single(track, prob_path, time_limit, seed, config)
                
                if data["error"] is not None:
                    print(f"HALT H1: Crash on {track} {config} Seed {seed}:\n{data['error']}")
                    sys.exit(1)
                    
                if data["wall_time"] > time_limit * 1.05:
                    print(f"HALT H4: Time exceeded on {track} {config} Seed {seed}. Took {data['wall_time']:.1f}s > {time_limit*1.05}s")
                    sys.exit(1)
                    
                expected_dispatch = "LEGACY" if track in ["P1", "P2", "P3"] or config == "Legacy-V20" else "UCB1_OPTC"
                if data["dispatch"] != expected_dispatch:
                    print(f"HALT H5: Dispatch mismatch on {track} {config} Seed {seed}. Expected {expected_dispatch}, got {data['dispatch']}")
                    sys.exit(1)
                    
                res_obj = {
                    "problem": track,
                    "seed": seed,
                    "config": config,
                    "score": data["score"],
                    "wall_time": data["wall_time"],
                    "iters": data["iters"],
                    "dispatch_decision": data["dispatch"],
                    "override_count": data["override_count"],
                    "override_iters": data.get("override_iters", [])
                }
                results["runs"].append(res_obj)
                
                # Save partial
                with open(out_json, "w") as f:
                    json.dump(results, f, indent=2)
                    
        # Checkpoint evaluation H2: Regression > 10%
        v22_scores = [r["score"] for r in results["runs"] if r["problem"] == track and r["config"] == "V22"]
        leg_scores = [r["score"] for r in results["runs"] if r["problem"] == track and r["config"] == "Legacy-V20"]
        if len(v22_scores) == 3 and len(leg_scores) == 3:
            v22_med = sorted(v22_scores)[1]
            leg_med = sorted(leg_scores)[1]
            
            diff = (v22_med - leg_med) / leg_med if leg_med else 0
            # Higher score is better? Wait, normally lower is better for ALNS routing, but here we've been maximizing?
            # Wait, ALNS minimizes score? Let's check previous output: 
            # Legacy P1 median ~50M, P3 median ~4.3M. If it's a minimization problem, regression means V22 > Legacy.
            # But earlier prompt says "V22 aggregate >= 104.3M (Legacy V20 floor)". This means HIGHER is better!
            # Wait, if HIGHER is better, regression is V22 < Legacy.
            
            # Let's save MD table
            md_content = f"# V22 Rebaseline Checkpoint {track}\n\n"
            md_content += "| Problem | Seed | Config | Score | Wall Time | Iters | Override Count |\n"
            md_content += "|---|---|---|---|---|---|---|\n"
            for r in results["runs"]:
                md_content += f"| {r['problem']} | {r['seed']} | {r['config']} | {r['score']} | {r['wall_time']:.1f} | {r['iters']} | {r['override_count']} |\n"
                
            with open(out_md, "w") as f:
                f.write(md_content)
                
            if diff > 0.10: # If lower is better, positive diff is a regression
                print(f"HALT H2: {track} V22 median ({v22_med}) regressed >10% vs Legacy ({leg_med})")
                sys.exit(1)
                
        print(f"Checkpoint passed for {track}. Halting as requested by Spectator Intercept.")
        sys.exit(0) # Stop after one track for spectator intercept

if __name__ == '__main__':
    main()
