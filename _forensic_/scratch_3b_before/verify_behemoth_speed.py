import subprocess
import time
import sys
import json

PROBLEMS = [
    ("P5", "../../train/prob_17.json", 120.0),
    ("P6", "../../train/prob_18.json", 120.0)
]
SEED = 13

print("Starting Behemoth Speed Verification...")
print("=======================================")

for track_name, prob_path, time_limit in PROBLEMS:
    print(f"\nRunning {track_name} ({prob_path}) for {time_limit}s...")
    
    cmd = [
        "python", "main.py",
        "--problem", prob_path,
        "--seed", str(SEED),
        "--time-limit", str(time_limit),
        "--no-auto-dispatch"
    ]
    
    start_time = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    end_time = time.time()
    
    wall_time = end_time - start_time
    
    if result.returncode != 0:
        print(f"CRASH detected on {track_name}: {result.stderr}")
        sys.exit(1)
        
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
            
    print(f"Dispatch: {dispatch}")
    print(f"Final Score: {score}")
    print(f"Total Iterations: {iters}")
    print(f"Wall Time: {wall_time:.1f}s")
    
    if iters is None or iters <= 5:
        print(f"FAIL: {track_name} failed to complete >5 iterations in {time_limit}s!")
        sys.exit(1)
    elif wall_time > time_limit + 15:
        print(f"FAIL: {track_name} HUNG! Took {wall_time:.1f}s, budget {time_limit}s!")
        sys.exit(1)
    else:
        print(f"PASS: {track_name} completed successfully.")

print("\nAll behemoth tracks passed verification!")
