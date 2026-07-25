import os, sys, json, time
sys.path.insert(0, os.path.abspath('ogc2026/baseline'))
import myalgorithm

prob_path = 'ogc2026/train/prob_17.json'
with open(prob_path) as f:
    prob = json.load(f)

# Override island model config to be fast and single-process for this test
myalgorithm.ISLAND_COUNT = 1
start_time = time.time()
sol = myalgorithm.solve(prob, 15.0)
print('Done in', time.time() - start_time)
