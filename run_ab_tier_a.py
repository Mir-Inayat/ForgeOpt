import json, sys, os
sys.path.insert(0, os.path.abspath('ogc2026/baseline'))
import myalgorithm, utils

print("| Instance | Score | Z1 | Z2 | Z3 |")
print("|---|---|---|---|---|")
for i in range(1, 6):
    with open(f'train/prob_{i}.json') as f:
        prob_info = json.load(f)
    
    sol = myalgorithm.algorithm(prob_info, timelimit=30.0)
    feas = utils.check_feasibility(prob_info, sol)
    score = feas.get("objective", "INFEASIBLE")
    z1 = feas.get("obj1")
    z2 = feas.get("obj2")
    z3 = feas.get("obj3")
    print(f"| prob_{i}.json | {score} | {z1} | {z2} | {z3} |")
