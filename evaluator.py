#!/usr/bin/env python3
import sys
import os
import json
import time

# Add the baseline folder to the Python path so we can import modules
sys.path.append(os.path.join(os.path.dirname(__file__), 'ogc2026', 'baseline'))

try:
    from myalgorithm import algorithm
    from utils import check_feasibility
except ImportError as e:
    print(f"Error importing modules: {e}")
    sys.exit(1)

def evaluate_problem(filepath, timelimit=60):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return None

    with open(filepath, 'r') as f:
        prob_info = json.load(f)

    print(f"==================================================")
    print(f"Evaluating: {os.path.basename(filepath)}")
    print(f"==================================================")

    start_time = time.time()
    # Run the algorithm
    solution = algorithm(prob_info, timelimit=timelimit)
    elapsed = time.time() - start_time

    print(f"\nAlgorithm completed in {elapsed:.2f} seconds.")

    # Check feasibility
    result = check_feasibility(prob_info, solution)

    if result["feasible"]:
        print(f"\nResult: PASS")
        print(f"Objective Value: {result['objective']:.2f}")
        print(f" - Tardiness (obj1): {result['obj1']:.2f}")
        print(f" - Workload Imbalance (obj2): {result['obj2']:.2f}")
        print(f" - Preference Penalty (obj3): {result['obj3']:.2f}")
        
        # Save solution
        out_dir = os.path.join(os.path.dirname(__file__), 'solutions')
        os.makedirs(out_dir, exist_ok=True)
        out_filename = os.path.basename(filepath).replace('.json', '_sol.json')
        out_path = os.path.join(out_dir, out_filename)
        with open(out_path, 'w') as f:
            json.dump(solution, f, indent=4)
        print(f"Solution saved to {out_path}")
    else:
        print(f"\nResult: INFEASIBLE (Stage {result['stage']})")
        print(f"Violations (up to 5):")
        for v in result["violations"][:5]:
            print(f"  - {v}")
    
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python evaluator.py <path_to_json> [timelimit]")
        sys.exit(1)
    
    filepath = sys.argv[1]
    timelimit = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
    
    evaluate_problem(filepath, timelimit)
