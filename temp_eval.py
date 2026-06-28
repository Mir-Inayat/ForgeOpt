
import sys
import json
import time
from ogc2026.baseline.myalgorithm import algorithm
from ogc2026.baseline.evaluator import check_feasibility
prob_info = json.load(open('train/prob_5.json'))
t0 = time.time()
sol = algorithm(prob_info, timelimit=30)
t1 = time.time()
feas = check_feasibility(prob_info, sol)
print(f'{feas} - Time: {t1-t0:.2f}')
            