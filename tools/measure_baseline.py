import os
import sys
import json
import time
import hashlib
import platform
import subprocess
import traceback

def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        content = f.read()
        h.update(content)
    return h.hexdigest()

def compute_lf_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        content = f.read().replace(b'\r\n', b'\n')
        h.update(content)
    return h.hexdigest()

def run_child_instance(prob_key, prob_path, timelimit, out_json_path):
    import random
    import numpy as np

    sys.path.insert(0, os.path.abspath('ogc2026/baseline'))
    import myalgorithm
    import utils

    random.seed(42)
    np.random.seed(42)

    t0 = time.time()
    result_data = {
        "instance": prob_key,
        "input_path": prob_path,
        "timelimit": timelimit,
        "seed": 42,
        "feasible": False,
        "stage": None,
        "objective": None,
        "elapsed_seconds": 0.0,
        "traceback": None
    }

    try:
        with open(prob_path, 'r', encoding='utf-8') as f:
            prob = json.load(f)

        sol = myalgorithm.algorithm(prob, timelimit=timelimit)
        t1 = time.time()
        result_data["elapsed_seconds"] = round(t1 - t0, 4)

        if sol is not None:
            res = utils.check_feasibility(prob, sol)
            result_data["feasible"] = bool(res.get("feasible", False))
            result_data["stage"] = res.get("stage")
            result_data["objective"] = res.get("objective")
        else:
            result_data["traceback"] = "Solver returned None solution."
    except Exception as e:
        t1 = time.time()
        result_data["elapsed_seconds"] = round(t1 - t0, 4)
        result_data["traceback"] = traceback.format_exc()

    os.makedirs(os.path.dirname(out_json_path), exist_ok=True)
    with open(out_json_path, 'w', encoding='utf-8') as f:
        json.dump(result_data, f, indent=2)

def main():
    if len(sys.argv) == 4 and sys.argv[1] == '--child':
        prob_key = sys.argv[2]
        out_json_path = sys.argv[3]
        inputs = {
            "prob_1": "train/prob_1.json",
            "prob_17": "train/prob_17.json",
            "prob_18": "train/prob_18.json"
        }
        run_child_instance(prob_key, inputs[prob_key], 60.0, out_json_path)
        return

    # Parent Orchestrator
    repo_root = os.path.abspath('.')
    diag_dir = os.path.join(repo_root, 'diagnostics', 'measured_baseline_ef7b19c')
    results_dir = os.path.join(diag_dir, 'results')
    os.makedirs(results_dir, exist_ok=True)

    harness_path = os.path.join(repo_root, 'tools', 'measure_baseline.py')
    harness_sha = compute_lf_sha256(harness_path)

    solver_files = [
        'ogc2026/baseline/alns_optimizer.py',
        'ogc2026/baseline/myalgorithm.py',
        'ogc2026/baseline/hybrid_engine.py',
        'ogc2026/baseline/geometry_oracle.py',
        'ogc2026/baseline/sequence_packer.py'
    ]
    solver_hashes_lf = {f: compute_lf_sha256(os.path.join(repo_root, f)) for f in solver_files}
    solver_hashes_raw = {f: compute_sha256(os.path.join(repo_root, f)) for f in solver_files}
    utils_sha_lf = compute_lf_sha256(os.path.join(repo_root, 'ogc2026/baseline/utils.py'))

    input_files = {
        "prob_1": "train/prob_1.json",
        "prob_17": "train/prob_17.json",
        "prob_18": "train/prob_18.json"
    }
    input_hashes = {k: compute_sha256(os.path.join(repo_root, v)) for k, v in input_files.items()}

    try:
        git_sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo_root).decode().strip()
    except Exception:
        git_sha = "ef7b19c29187e18066675dc5d1c2f0f7c73496b9"

    manifest = {
        "source_commit_sha": git_sha,
        "python_version": sys.version,
        "platform": platform.platform(),
        "harness_sha256_lf": harness_sha,
        "utils_sha256_lf": utils_sha_lf,
        "solver_files_sha256_lf": solver_hashes_lf,
        "solver_files_sha256_raw": solver_hashes_raw,
        "input_files_sha256": input_hashes,
        "instances": ["prob_1", "prob_17", "prob_18"],
        "timelimit": 60.0,
        "seed": 42
    }

    manifest_path = os.path.join(diag_dir, 'manifest.json')
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)

    print(f"Manifest written to {manifest_path}")

    # Launch separate child process for each instance
    for prob_key in ["prob_1", "prob_17", "prob_18"]:
        out_json = os.path.join(results_dir, f"{prob_key}_result.json")
        print(f"Launching child process for {prob_key}...")
        cmd = [sys.executable, harness_path, '--child', prob_key, out_json]
        res = subprocess.run(cmd, cwd=repo_root)
        print(f"Child process for {prob_key} exited with code {res.returncode}")

if __name__ == '__main__':
    main()
