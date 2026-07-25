import subprocess, json, statistics, argparse, datetime, pathlib
from pathlib import Path
import os

PROBLEMS = [f"../../train/prob_{i}.json" for i in [1, 2, 3, 4]]
N_SEEDS = 5
SEEDS = [42, 43, 44, 45, 46]

CONDITIONS = [
    ("legacy",                         ["--legacy-selection"]),
    ("ucb1",                           []),
    ("ucb1_optC",                      ["--bandit-time-normalize"]),
    ("ucb1_asymPrior",                 ["--bandit-asymmetric-prior", "--bandit-time-normalize"]),
    ("ucb1_legacyOverride_optCReward", ["--bandit-legacy-repair-override", "--bandit-time-normalize"]),
]

def run_one(problem, seed, extra_args, label):
    # Ensure trace directory exists
    pathlib.Path("benchmarks/results").mkdir(parents=True, exist_ok=True)
    trace_path = f"benchmarks/results/trace_{label}_seed{seed}.jsonl"
    
    cmd = [
        "python", "main.py", 
        "--problem", problem, 
        "--seed", str(seed), 
        "--time-limit", "60.0",
        "--bandit-condition-label", label,
        "--bandit-telemetry", f"benchmarks/results/trace_{label}_seed{seed}"
    ] + extra_args
    
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    
    score = None
    iters = None
    bandit_state = {}
    for line in result.stdout.splitlines():
        if line.startswith("FINAL_SCORE:"):
            score = float(line.split(":", 1)[1].strip())
        elif line.startswith("TOTAL_ITERS:"):
            iters = int(line.split(":", 1)[1].strip())
        elif line.startswith("BANDIT_"):
            key, val = line.split(":", 1)
            bandit_state[key.strip()] = eval(val.strip())
            
    if score is None:
        raise RuntimeError(f"No FINAL_SCORE for {problem} seed={seed}\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}")
        
    # Read trace to get selection counts and iter_at_convergence
    actual_trace_path = f"{trace_path}_{problem.replace('/', '_').replace('\\', '_')}.jsonl"
    repair_selection_counts = {"greedy_insertion": 0, "regret_2_insertion": 0}
    iter_at_convergence = None
    wall_time_s = 0.0
    
    if os.path.exists(actual_trace_path):
        import ast
        with open(actual_trace_path) as f:
            lines = f.readlines()
        
        last_leader = None
        streak = 0
        for i, line in enumerate(lines):
            try:
                data = json.loads(line)
            except:
                continue
            r_op = data.get("r_op")
            if r_op == 0:
                repair_selection_counts["greedy_insertion"] += 1
            elif r_op == 1:
                repair_selection_counts["regret_2_insertion"] += 1
                
            wall_time_s += data.get("iter_seconds", 0.0)
            
            repair_Q = data.get("repair_Q", None)
            if repair_Q and len(repair_Q) == 2:
                leader = 0 if repair_Q[0] > repair_Q[1] else 1
                if leader != last_leader:
                    last_leader = leader
                    iter_at_convergence = None
                else:
                    if iter_at_convergence is None:
                        iter_at_convergence = data.get("iter")
                        
    # Dump run telemetry
    prob_id = problem.split("/")[-1].replace(".json", "")
    run_telemetry = {
        "condition": label,
        "problem": prob_id,
        "seed": seed,
        "n_iterations": iters,
        "final_score": score,
        "wall_time_s": wall_time_s,
        "destroy_Q_final": bandit_state.get("BANDIT_DESTROY_Q", []),
        "destroy_n_final": bandit_state.get("BANDIT_DESTROY_N", []),
        "repair_Q_final": bandit_state.get("BANDIT_REPAIR_Q", []),
        "repair_n_final": bandit_state.get("BANDIT_REPAIR_N", []),
        "repair_selection_counts": repair_selection_counts,
        "iter_at_convergence": iter_at_convergence
    }
    
    tel_out = f"benchmarks/results/telemetry_{label}_{prob_id}_{seed}.json"
    with open(tel_out, "w") as f:
        json.dump(run_telemetry, f, indent=2)
        
    return {"score": score, "iters": iters, "telemetry": run_telemetry}

def main():
    results = {}
    for prob in PROBLEMS:
        print(f"\n--- Running problem: {prob} ---")
        prob_results = {}
        import concurrent.futures
        
        for name, args in CONDITIONS:
            trials = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
                futures = {executor.submit(run_one, prob, seed, args, name): seed for seed in SEEDS}
                for future in concurrent.futures.as_completed(futures):
                    try:
                        trials.append(future.result())
                    except Exception as exc:
                        print(f"Seed {futures[future]} generated an exception: {exc}")
                        import traceback; traceback.print_exc()
                        import sys; sys.exit(1)
            
            prob_results[name] = trials
            results[(prob, name)] = trials
            scores = [r["score"] for r in trials]
            iters_list = [r["iters"] for r in trials if r["iters"] is not None]
            
            if len(scores) > 1:
                print(f"{prob:30s} {name:30s} "
                      f"mean_score={statistics.mean(scores):.1f} "
                      f"stdev={statistics.stdev(scores):.1f} "
                      f"mean_iters={statistics.mean(iters_list) if iters_list else 0:.1f}", flush=True)
            else:
                print(f"{prob:30s} {name:30s} mean={scores[0]:.1f} min={scores[0]:.1f}", flush=True)
                
        # Halt check
        legacy_scores = [r["score"] for r in prob_results["legacy"]]
        legacy_mean = statistics.mean(legacy_scores)
        
        for name in [c[0] for c in CONDITIONS if c[0] != "legacy"]:
            mean_score = statistics.mean([r["score"] for r in prob_results[name]])
            ratio = mean_score / legacy_mean if legacy_mean > 0 else 1.0
            if ratio > 1.10:
                print(f"\n[!] HALTING BENCHMARK: >10% regression detected on {prob}")
                print(f"Condition '{name}' scored {mean_score:.1f} vs Legacy {legacy_mean:.1f} (ratio={ratio:.4f})")
                print("Halting per architect protocol - awaiting OPUS4.7 review")
                save_aggregate(results)
                import sys; sys.exit(1)
                
    save_aggregate(results)
                
def _stringify_tuple_keys(d):
    if not isinstance(d, dict):
        return d
    result = {}
    for k, v in d.items():
        if isinstance(k, tuple):
            new_key = "::".join(str(x) for x in k)
        else:
            new_key = k
        if isinstance(v, dict):
            result[new_key] = _stringify_tuple_keys(v)
        elif isinstance(v, list):
            result[new_key] = [_stringify_tuple_keys(item) if isinstance(item, dict) else item for item in v]
        else:
            result[new_key] = v
    return result

def save_aggregate(results):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = f"benchmarks/results/ab_phase2_{timestamp}.json"
    pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(_stringify_tuple_keys({
            "timestamp": timestamp,
            "config": {"time_limit": 60, "n_seeds": N_SEEDS},
            "results": results
        }), f, indent=2)
    print(f"\nFull aggregate results saved to {out_path}")

if __name__ == "__main__":
    main()
