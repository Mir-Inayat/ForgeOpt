
import sys, json, time, random
sys.path.insert(0, r"c:/Users/inayat/Desktop/HardestChallenge/_v18_baseline_rebuild")
from myalgorithm import algorithm
from utils import check_feasibility

random.seed(13)
with open(r"train/prob_17.json") as f:
    prob_info = json.load(f)

t0 = time.time()
sol = algorithm(prob_info, 1200)
t_wall = time.time() - t0

try:
    eval_res = check_feasibility(prob_info, sol)
    if eval_res["feasible"]:
        tard = eval_res['objective']
    else:
        print("INFEASIBLE")
        tard = -1
except Exception as e:
    print(f"Eval Error: {e}")
    tard = -1

print(f"\n__RESULT__: tardiness={tard} wallclock_s={t_wall}")
