import json
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'ogc2026', 'baseline'))
from evaluator import evaluate_problem

if __name__ == "__main__":
    print("Running debug_multidrop.py on prob_1.json...")
    result = evaluate_problem("train/prob_1.json", timelimit=15)
    print("\nResult Dict:", result)
