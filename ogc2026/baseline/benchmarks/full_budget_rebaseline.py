import os
import sys
import json
import time
import argparse
import subprocess
import pathlib
import statistics
import concurrent.futures
import psutil

# Track definitions
TRACKS = {
    "P1": {"file": "../../train/prob_1.json", "budget": 60},
    "P2": {"file": "../../train/prob_2.json", "budget": 120},
    "P3": {"file": "../../train/prob_3.json", "budget": 300},
    "P4": {"file": "../../train/prob_4.json", "budget": 600},
    "P5": {"file": "../../train/prob_5.json", "budget": 1200},
    "P6": {"file": "../../train/prob_6.json", "budget": 1800}
}

CONDITIONS = [
    ("legacy", ["--legacy-selection"]),
    ("shipped", [])
]

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=str, required=True)
    parser.add_argument("--output-dir", type=str, required=True)
    parser.add_argument("--checkpoint-after", type=str, default="")
    return parser.parse_args()

def check_q_collapse(run_info):
    if run_info["track"] in ["P5", "P6"] and run_info["condition"] == "shipped":
        n_vec = run_info["bandit_repair_n"]
        if n_vec and sum(n_vec) > 0:
            for i, n in enumerate(n_vec):
                if n / sum(n_vec) > 0.90:
                    print(f"[WARNING] Q-Collapse on {run_info['track']} seed {run_info['seed']}: Arm {i} got {n/sum(n_vec)*100:.1f}% pulls")

def run_single(track_name, condition_name, condition_args, seed, output_dir):
    budget = TRACKS[track_name]["budget"]
    prob_file = TRACKS[track_name]["file"]
    per_run_dir = os.path.join(output_dir, "per_run")
    os.makedirs(per_run_dir, exist_ok=True)
    
    out_file = os.path.join(per_run_dir, f"{track_name}_{condition_name}_{seed}.json")
    if os.path.exists(out_file):
        with open(out_file) as f:
            return json.load(f)
            
    trace_path = os.path.join(output_dir, f"trace_{track_name}_{condition_name}_{seed}")
    cmd = [
        "python", "main.py",
        "--problem", prob_file,
        "--seed", str(seed),
        "--time-limit", str(budget),
        "--bandit-telemetry", trace_path
    ] + condition_args
    
    print(f"[{time.strftime('%H:%M:%S')}] START {track_name} {condition_name} seed={seed} budget={budget}s", flush=True)
    
    start_time = time.time()
    try:
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        # We will monitor memory usage
        peak_rss_mb = 0.0
        try:
            ps_proc = psutil.Process(process.pid)
        except psutil.NoSuchProcess:
            ps_proc = None
            
        while process.poll() is None:
            if ps_proc:
                try:
                    mem_info = ps_proc.memory_info()
                    rss_mb = mem_info.rss / (1024 * 1024)
                    peak_rss_mb = max(peak_rss_mb, rss_mb)
                except psutil.NoSuchProcess:
                    pass
            time.sleep(1.0)
            if time.time() - start_time > budget + 15:
                process.kill()
                raise subprocess.TimeoutExpired(cmd, budget + 15)
                
        stdout, stderr = process.communicate()
        
    except subprocess.TimeoutExpired:
        print(f"[HALT] Wall-time overrun on {track_name} {condition_name} seed={seed}")
        sys.exit(3)
        
    wall_time = time.time() - start_time
    
    if process.returncode != 0:
        with open(os.path.join(output_dir, "HALT_CRASH.md"), "w") as f:
            f.write(f"# Crash on {track_name} {condition_name} seed={seed}\n\nSTDOUT:\n{stdout}\n\nSTDERR:\n{stderr}")
        print(f"[HALT] Process crashed on {track_name} {condition_name} seed={seed}")
        sys.exit(2)
        
    score = None
    iters = None
    bandit_state = {}
    for line in stdout.splitlines():
        if line.startswith("FINAL_SCORE:"):
            score = float(line.split(":", 1)[1].strip())
        elif line.startswith("TOTAL_ITERS:"):
            iters = int(line.split(":", 1)[1].strip())
        elif line.startswith("BANDIT_"):
            key, val = line.split(":", 1)
            bandit_state[key.strip()] = eval(val.strip())
            
    # Parse telemetry for Q tables
    actual_trace = f"{trace_path}_{prob_file.replace('/', '_').replace('\\', '_')}.jsonl"
    destroy_q = None
    destroy_n = None
    repair_q = None
    repair_n = None
    if os.path.exists(actual_trace):
        with open(actual_trace) as f:
            lines = f.readlines()
            if lines:
                try:
                    last_data = json.loads(lines[-1])
                    repair_q = last_data.get("repair_Q")
                    repair_n = bandit_state.get("BANDIT_REPAIR_N")
                    destroy_q = last_data.get("destroy_Q")
                    destroy_n = bandit_state.get("BANDIT_DESTROY_N")
                except:
                    pass
                    
    run_info = {
        "track": track_name,
        "condition": condition_name,
        "seed": seed,
        "time_budget_s": budget,
        "final_score": score,
        "total_iters": iters,
        "wall_time_s": wall_time,
        "peak_rss_mb": peak_rss_mb,
        "bandit_destroy_q": destroy_q,
        "bandit_destroy_n": destroy_n,
        "bandit_repair_q": repair_q,
        "bandit_repair_n": repair_n,
        "iters_per_100s": (iters / wall_time * 100) if wall_time > 0 else 0,
        "new_best_count": 0, # not cleanly parsed rn
        "accept_worse_count": 0
    }
    
    with open(out_file, "w") as f:
        json.dump(run_info, f, indent=2)
        
    print(f"[{time.strftime('%H:%M:%S')}] DONE {track_name} {condition_name} seed={seed} score={score:.0f} iters={iters}", flush=True)
    check_q_collapse(run_info)
    return run_info

def check_regression(track, results, output_dir):
    legacy_scores = [r["final_score"] for r in results if r["condition"] == "legacy"]
    shipped_scores = [r["final_score"] for r in results if r["condition"] == "shipped"]
    
    if len(legacy_scores) == 3 and len(shipped_scores) == 3:
        legacy_mean = statistics.mean(legacy_scores)
        shipped_mean = statistics.mean(shipped_scores)
        
        # HardestChallenge is MINIMIZATION. Regression means shipped > legacy.
        # 5% regression = shipped_mean > legacy_mean * 1.05
        # The prompt says: "mean(shipped) < mean(legacy) * 0.95" which is a 5% regression for maximization.
        # We will handle minimization strictly: 
        delta = (shipped_mean - legacy_mean) / legacy_mean
        if delta > 0.05:
            halt_file = os.path.join(output_dir, "HALT_REGRESSION.md")
            with open(halt_file, "w") as f:
                f.write(f"# Regression Halt on {track}\n")
                f.write(f"Legacy mean: {legacy_mean:.0f}\nShipped mean: {shipped_mean:.0f} (Delta: {delta*100:+.2f}%)\n")
            print(f"\n[HALT] Regression on {track}: shipped ({shipped_mean:.0f}) is >5% worse than legacy ({legacy_mean:.0f}).")
            sys.exit(1)

def main():
    args = parse_args()
    seeds = [int(x) for x in args.seeds.split(",")]
    checkpoints = args.checkpoint_after.split(",") if args.checkpoint_after else []
    
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Save manifest
    manifest_path = os.path.join(args.output_dir, "run_manifest.json")
    if not os.path.exists(manifest_path):
        with open(manifest_path, "w") as f:
            json.dump({"seeds": seeds, "checkpoints": checkpoints}, f, indent=2)
    else:
        with open(manifest_path) as f:
            manifest = json.load(f)
            checkpoints = manifest.get("checkpoints", [])
            
    state_file = os.path.join(args.output_dir, "state.json")
    completed_checkpoints = []
    if os.path.exists(state_file):
        with open(state_file) as f:
            completed_checkpoints = json.load(f).get("completed_checkpoints", [])
            
    track_order = ["P1", "P2", "P3", "P4", "P5", "P6"]
    
    for c_id, checkpoint in enumerate(["P1,P2,P3", "P4", "P5"]):
        if checkpoint in completed_checkpoints:
            continue
            
        tracks_to_run = checkpoint.split(",")
        print(f"\n=== Starting Checkpoint Phase: {checkpoint} ===", flush=True)
        
        for track in tracks_to_run:
            track_results = []
            
            # P1-P4 can be parallelized, P5/P6 must be sequential
            max_workers = 3 if track not in ["P5", "P6"] else 1
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = []
                for seed in seeds:
                    for cond_name, cond_args in CONDITIONS:
                        futures.append(executor.submit(run_single, track, cond_name, cond_args, seed, args.output_dir))
                        
                for future in concurrent.futures.as_completed(futures):
                    try:
                        res = future.result()
                        track_results.append(res)
                    except Exception as e:
                        print(f"Exception in run: {e}")
                        import traceback; traceback.print_exc()
                        sys.exit(4)
                        
            # Check regression for the track
            check_regression(track, track_results, args.output_dir)
            
        completed_checkpoints.append(checkpoint)
        with open(state_file, "w") as f:
            json.dump({"completed_checkpoints": completed_checkpoints}, f)
            
        print(f"\nCHECKPOINT_REACHED: {checkpoint}", flush=True)
        sys.exit(0) # Exit to let AI ping the user!

    print("\nALL RUNS COMPLETE", flush=True)

if __name__ == "__main__":
    main()
