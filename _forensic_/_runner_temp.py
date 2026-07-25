
import sys, os, json, time, random
sys.path.insert(0, os.path.abspath(r"_forensic_/scratch_3b_move3b"))
import myalgorithm
import utils

with open(r"train/prob_17.json", "r") as f:
    prob_info = json.load(f)

random.seed(42)
start = time.time()
try:
    sol = myalgorithm.algorithm(prob_info, timelimit=60.0)
    elapsed = time.time() - start
    feas = utils.check_feasibility(prob_info, sol)
    print(json.dumps({"obj": feas["objective"], "feas": feas["feasible"], "elapsed": elapsed, "exc": "None"}))
except Exception as e:
    elapsed = time.time() - start
    print(json.dumps({"obj": None, "feas": False, "elapsed": elapsed, "exc": type(e).__name__ + ": " + str(e)[:200]}))
