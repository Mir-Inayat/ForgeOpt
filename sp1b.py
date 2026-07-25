import json, glob
for f in sorted(glob.glob('train/prob_*.json')):
    d = json.load(open(f))
    w = d.get('weights', {'w1': 1.0, 'w2': 1.0, 'w3': 1.0})
    print(f'{f}: w1={w.get("w1", 1)}, w2={w.get("w2", 1)}, w3={w.get("w3", 1)}')
