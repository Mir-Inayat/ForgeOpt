import json

with open('benchmarks/results/v22_rebaseline_20260705_1910.json', 'r') as f:
    data = json.load(f)

for r in data['runs']:
    if r['problem'] in ['P2', 'P3']:
        print(f"{r['problem']} {r['config']} Seed {r['seed']}: DISPATCH={r['dispatch_decision']}, OVERRIDE={r['override_count']}")
