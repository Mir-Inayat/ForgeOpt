import os, sys, json, time, random, shutil, subprocess, csv
import concurrent.futures

runs = [
    ("P1", "train/prob_1.json", 60, "LEGACY_TIER_A", 100),
    ("P2", "train/prob_2.json", 120, "LEGACY_TIER_A", 100),
    ("P3", "train/prob_3.json", 300, "LEGACY_TIER_A", 100),
    ("P4", "train/prob_13.json", 600, "BANDIT_DESTROY_ONLY_TIER_B", 250),
    ("P5", "train/prob_17.json", 1200, "BANDIT_DESTROY_ONLY_TIER_B", 300),
    ("P6", "train/prob_18.json", 1800, "BANDIT_DESTROY_ONLY_TIER_B", 300),
]
seeds = [13, 29, 47]
configs = ["V18", "V22a"]

def run_instance(config, track, prob_file, timelimit, seed):
    log_file = f"_move_2a_runs/{config}_{track}_seed{seed}.log"
    # Create wrapper script for this run
    wrapper_code = f"""
import sys, json, time, random
sys.path.insert(0, r"c:/Users/inayat/Desktop/HardestChallenge/{"_v18_baseline_rebuild" if config == "V18" else "ogc2026/baseline"}")
from myalgorithm import algorithm
from utils import check_feasibility

random.seed({seed})
with open(r"{prob_file}") as f:
    prob_info = json.load(f)

t0 = time.time()
sol = algorithm(prob_info, {timelimit})
t_wall = time.time() - t0

try:
    eval_res = check_feasibility(prob_info, sol)
    if eval_res["feasible"]:
        tard = eval_res['objective']
    else:
        print("INFEASIBLE")
        tard = -1
except Exception as e:
    print(f"Eval Error: {{e}}")
    tard = -1

print(f"\\n__RESULT__: tardiness={{tard}} wallclock_s={{t_wall}}")
"""
    wrapper_path = f"_move_2a_runs/wrapper_{config}_{track}_{seed}.py"
    with open(wrapper_path, "w", encoding="utf-8") as f:
        f.write(wrapper_code)
    
    with open(log_file, "w", encoding="utf-8") as out_f:
        p = subprocess.run([sys.executable, wrapper_path], stdout=out_f, stderr=subprocess.STDOUT)
    
    # Parse log for results
    tard = -1
    wall = -1.0
    dispatch_decision = ""
    n_blocks_obs = -1
    exit_code = p.returncode
    
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        for line in lines:
            if line.startswith("__RESULT__:"):
                parts = line.strip().split()
                tard = float(parts[1].split('=')[1])
                wall = float(parts[2].split('=')[1])
            elif line.startswith("[V22a DISPATCH]"):
                # [V22a DISPATCH] n_blocks=250 timelimit=600 tier=BANDIT_DESTROY_ONLY_TIER_B ...
                try:
                    parts = line.strip().split()
                    n_blocks_obs = int([p for p in parts if p.startswith("n_blocks=")][0].split("=")[1])
                    dispatch_decision = [p for p in parts if p.startswith("tier=")][0].split("=")[1]
                except:
                    pass
    
    return {
        "config": config,
        "track": track,
        "seed": seed,
        "tardiness": tard,
        "wallclock_s": wall,
        "dispatch_decision": dispatch_decision,
        "n_blocks_observed": n_blocks_obs,
        "exit_code": exit_code
    }

if __name__ == "__main__":
    os.makedirs("_move_2a_runs", exist_ok=True)
    os.makedirs("_v18_baseline_rebuild", exist_ok=True)
    try:
        subprocess.run(["tar", "-xf", "solution_v18.zip", "-C", "_v18_baseline_rebuild"], check=True)
    except Exception as e:
        print(e)
    
    tasks = []
    for config in configs:
        for track, prob, tl, exp_disp, exp_n in runs:
            for seed in seeds:
                tasks.append((config, track, prob, tl, seed))

    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(run_instance, *t): t for t in tasks}
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            results.append(res)
            print(f"Finished {res['config']} {res['track']} seed {res['seed']} - tardiness: {res['tardiness']}, exit: {res['exit_code']}")

    # Save raw runs
    os.makedirs("_move_2a_handoff", exist_ok=True)
    with open("_move_2a_handoff/runs_36.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["config", "track", "seed", "tardiness", "wallclock_s", "dispatch_decision", "n_blocks_observed", "exit_code"])
        writer.writeheader()
        for r in results:
            writer.writerow(r)

    # Aggregate
    agg = {}
    for r in results:
        key = (r['track'], r['config'])
        if key not in agg:
            agg[key] = []
        agg[key].append(r['tardiness'])

    with open("_move_2a_handoff/per_tier_delta.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["track", "V18_median", "V22a_median", "delta_abs", "delta_pct", "verdict"])
        for track, _, _, _, _ in runs:
            v18_scores = sorted(agg.get((track, "V18"), []))
            v22a_scores = sorted(agg.get((track, "V22a"), []))
            v18_med = v18_scores[1] if len(v18_scores)==3 else -1
            v22a_med = v22a_scores[1] if len(v22a_scores)==3 else -1
            if v18_med > 0:
                delta = v22a_med - v18_med
                pct = (delta / v18_med) * 100
            else:
                delta = 0
                pct = 0
            verdict = "PASS" if pct <= 5.0 else "FAIL"
            writer.writerow([track, v18_med, v22a_med, delta, f"{pct:.2f}%", verdict])

