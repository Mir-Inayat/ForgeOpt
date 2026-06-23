import json
import sys
import os
import time

sys.path.append(os.path.join(os.path.dirname(__file__), 'ogc2026', 'baseline'))
from evaluator import evaluate_problem

if __name__ == "__main__":
    print("Running with 60-second timelimit to test the Failsafe natively...")
    result = evaluate_problem("train/prob_1.json", timelimit=60.0)
    print("\nResult Dict:", result)
