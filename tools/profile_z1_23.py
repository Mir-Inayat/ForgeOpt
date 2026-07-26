import sys
import os
import json
import cProfile
import pstats
import io
import subprocess
import random
import numpy as np

# Ensure path includes ogc2026/baseline
sys.path.insert(0, os.path.abspath('ogc2026/baseline'))

def get_git_sha():
    try:
        res = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "unknown_commit"

def profile_instance(prob_name, prob_path, timelimit=60.0, out_dir="."):
    print(f"\n==========================================")
    print(f"PROFILING {prob_name} (seed=42, limit={timelimit}s)")
    print(f"==========================================")

    # Set environment variables for profiler
    profile_json_path = os.path.join(out_dir, f"{prob_name}_counters.json")
    os.environ["OGC_PROFILE"] = "1"
    os.environ["OGC_PROFILE_OUTPUT"] = profile_json_path

    import myalgorithm
    import utils

    random.seed(42)
    np.random.seed(42)

    with open(prob_path, "r", encoding="utf-8") as f:
        prob_info = json.load(f)

    # cProfile runner
    pr = cProfile.Profile()
    pr.enable()

    sol = myalgorithm.algorithm(prob_info, timelimit=timelimit)

    pr.disable()

    feas = utils.check_feasibility(prob_info, sol)
    print(f"RESULT {prob_name}: Feasible={feas['feasible']}, Stage={feas.get('stage')}, Obj={feas.get('objective')}")

    # Save cProfile pstats & text summary
    pstats_path = os.path.join(out_dir, f"{prob_name}_cprofile.prof")
    pr.dump_stats(pstats_path)

    s = io.StringIO()
    ps = pstats.Stats(pr, stream=s)
    ps.strip_dirs()

    # Top 25 cumulative time
    s.write("=== TOP 25 CUMULATIVE TIME ===\n")
    ps.sort_stats("cumtime").print_stats(25)

    # Top 25 internal time
    s.write("\n=== TOP 25 INTERNAL TIME (TOTTIME) ===\n")
    ps.sort_stats("tottime").print_stats(25)

    txt_path = os.path.join(out_dir, f"{prob_name}_cprofile.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(s.getvalue())

    print(f"Saved stats to {txt_path} and {profile_json_path}")

def main():
    commit_sha = get_git_sha()
    out_dir = os.path.join("diagnostics", "z1_23_profile", commit_sha)
    os.makedirs(out_dir, exist_ok=True)
    print(f"Diagnostics directory: {out_dir}")

    instances = [
        ("prob_1", "train/prob_1.json"),
        ("prob_17", "train/prob_17.json"),
        ("prob_18", "train/prob_18.json"),
    ]

    for name, path in instances:
        profile_instance(name, path, timelimit=60.0, out_dir=out_dir)

    print(f"\nAll profiling completed for commit {commit_sha}.")

if __name__ == "__main__":
    main()
