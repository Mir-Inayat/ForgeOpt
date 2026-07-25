import os
import json
import subprocess
import time
from datetime import datetime

RESULTS_DIR = "benchmarks/results/full_budget_rebaseline_tiered"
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

def run_track_seed(track_name, prob_path, time_limit, seed):
    cmd = [
        "python", "main.py",
        "--problem", prob_path,
        "--seed", str(seed),
        "--time-limit", str(time_limit)
    ]
    
    print(f"Running {track_name} Seed {seed} for {time_limit}s...")
    start_time = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    end_time = time.time()
    
    # Check for hang/crash
    wall_time = end_time - start_time
    if result.returncode != 0:
        print(f"CRASH detected on {track_name} Seed {seed}: {result.stderr}")
        return None
    if wall_time > time_limit + 15:
        print(f"HANG detected on {track_name} Seed {seed}. Took {wall_time:.1f}s, budget {time_limit}s")
        return None
        
    score = None
    iters = None
    dispatch = None
    for line in result.stdout.splitlines():
        if line.startswith("FINAL_SCORE:"):
            score = float(line.split(":", 1)[1].strip())
        elif line.startswith("TOTAL_ITERS:"):
            iters = int(line.split(":", 1)[1].strip())
        elif line.startswith("[DISPATCH]"):
            dispatch = line.strip()
            
    return {
        "track": track_name,
        "seed": seed,
        "budget": time_limit,
        "score": score,
        "iters": iters,
        "dispatch_msg": dispatch,
        "wall_time": wall_time
    }

def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = os.path.join(RESULTS_DIR, f"rebaseline_{timestamp}.jsonl")
    
    print(f"Starting tiered rebaseline. Saving to {out_file}")
    
    all_results = []
    
    with open(out_file, "w") as f:
        # Run sequentially to respect memory limits and prevent CPU contention
        for track_name in ["P1", "P2", "P3", "P4", "P5", "P6"]:
            prob_path, time_limit = TRACKS[track_name]
            for seed in SEEDS:
                res = run_track_seed(track_name, prob_path, time_limit, seed)
                if res is None:
                    print(f"Skipping {track_name} Seed {seed} due to crash/hang.")
                    continue
                
                f.write(json.dumps(res) + "\n")
                f.flush()
                all_results.append(res)
                
    print("\n--- RESULTS SUMMARY ---")
    for track_name in ["P1", "P2", "P3", "P4", "P5", "P6"]:
        track_scores = [r["score"] for r in all_results if r["track"] == track_name and r["score"] is not None]
        track_iters = [r["iters"] for r in all_results if r["track"] == track_name and r["iters"] is not None]
        if not track_scores:
            continue
            
        mean_score = sum(track_scores) / len(track_scores)
        sorted_scores = sorted(track_scores)
        median_score = sorted_scores[1] if len(sorted_scores) == 3 else sorted_scores[len(sorted_scores)//2]
        mean_iters = sum(track_iters) / len(track_iters)
        print(f"{track_name}: Mean {mean_score:,.1f}, Median {median_score:,.1f}, Mean Iters {mean_iters:.1f}")

if __name__ == '__main__':
    main()
