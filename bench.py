import sys, os, json, time
sys.path.append(os.path.join(os.getcwd(), 'ogc2026', 'baseline'))
from myalgorithm import algorithm
from evaluator import check_feasibility

probs = ['prob_1.json', 'prob_2.json', 'prob_3.json', 'prob_4.json', 'prob_5.json']
for p in probs:
    path = f'train/{p}'
    if os.path.exists(path):
        prob_info = json.load(open(path))
        t0 = time.time()
        try:
            sol = algorithm(prob_info, timelimit=20)
            t1 = time.time()
            feas = check_feasibility(prob_info, sol)
            print(f'{p} | Feasible: {feas["feasible"]} | Objective: {feas["objective"]} | Time: {t1-t0:.2f}s')
        except Exception as e:
            print(f'{p} | Error: {e}')
