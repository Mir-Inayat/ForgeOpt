"""Evaluate current solver on hidden test instances."""
import os
import sys
import json
import time
import random
import hashlib
import subprocess

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(REPO_ROOT, 'ogc2026', 'baseline'))

HIDDEN_DIR = os.path.join(REPO_ROOT, 'hidden_test')
RESULTS_DIR = os.path.join(REPO_ROOT, 'hidden_test', 'results')

# Time limits from the competition report
TIME_LIMITS = {
    'prob_1': 60,
    'prob_2': 120,
    'prob_3': 240,
    'prob_4': 480,
    'prob_5': 600,
    'prob_6': 900,
}

def run_child(prob_key, prob_path, timelimit, out_json_path):
    """Run in child process mode."""
    import numpy as np
    import myalgorithm
    import utils

    random.seed(42)
    np.random.seed(42)

    t0 = time.time()
    result = {
        "instance": prob_key,
        "timelimit": timelimit,
        "seed": 42,
        "feasible": False,
        "stage": None,
        "objective": None,
        "obj1": None,
        "obj2": None,
        "obj3": None,
        "elapsed_seconds": 0.0,
        "traceback": None,
    }

    try:
        with open(prob_path, 'r') as f:
            prob = json.load(f)

        sol = myalgorithm.algorithm(prob, timelimit=timelimit)
        t1 = time.time()
        result["elapsed_seconds"] = round(t1 - t0, 4)

        if sol is not None:
            res = utils.check_feasibility(prob, sol)
            result["feasible"] = bool(res.get("feasible", False))
            result["stage"] = res.get("stage")
            result["objective"] = res.get("objective")
            result["obj1"] = res.get("obj1")
            result["obj2"] = res.get("obj2")
            result["obj3"] = res.get("obj3")
        else:
            result["traceback"] = "Solver returned None."
    except Exception:
        import traceback as tb
        t1 = time.time()
        result["elapsed_seconds"] = round(t1 - t0, 4)
        result["traceback"] = tb.format_exc()

    os.makedirs(os.path.dirname(out_json_path), exist_ok=True)
    with open(out_json_path, 'w') as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))


def main():
    if len(sys.argv) == 4 and sys.argv[1] == '--child':
        prob_key = sys.argv[2]
        out_path = sys.argv[3]
        prob_path = os.path.join(HIDDEN_DIR, prob_key + '.json')
        run_child(prob_key, prob_path, TIME_LIMITS[prob_key], out_path)
        return

    # Parent orchestrator
    os.makedirs(RESULTS_DIR, exist_ok=True)
    harness = os.path.abspath(__file__)

    for prob_key in sorted(TIME_LIMITS.keys()):
        out_json = os.path.join(RESULTS_DIR, prob_key + '_result.json')
        print('=' * 60)
        print('Running %s (timelimit=%ds)...' % (prob_key, TIME_LIMITS[prob_key]))
        print('=' * 60)
        cmd = [sys.executable, harness, '--child', prob_key, out_json]
        subprocess.run(cmd, cwd=REPO_ROOT)
        print()

    # Summary
    print('\n' + '=' * 70)
    print('HIDDEN TEST EVALUATION SUMMARY')
    print('=' * 70)
    total_obj = 0
    for prob_key in sorted(TIME_LIMITS.keys()):
        rp = os.path.join(RESULTS_DIR, prob_key + '_result.json')
        if os.path.exists(rp):
            r = json.load(open(rp))
            obj = r.get('objective', 'N/A')
            feas = r.get('feasible', False)
            elapsed = r.get('elapsed_seconds', 0)
            stage = r.get('stage', '?')
            print('%s: feasible=%s stage=%s objective=%s elapsed=%.1fs' % (prob_key, feas, stage, obj, elapsed))
            if isinstance(obj, (int, float)):
                total_obj += obj
        else:
            print('%s: NO RESULT FILE' % prob_key)
    print('-' * 70)
    print('TOTAL OBJECTIVE: %s' % total_obj)


if __name__ == '__main__':
    main()
