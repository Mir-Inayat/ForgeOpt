import json, os, glob

files = sorted(glob.glob('train/prob_*.json'))
print(f'Found {len(files)} training problem files')
print()

header = f"{'File':<20} {'n_blocks':>8} {'n_bays':>6} {'w1':>6} {'w2':>6} {'w3':>6} {'mean_slack':>12} {'sum_pt':>10}"
print(header)
print('-' * len(header))

for f in files:
    with open(f) as fh:
        d = json.load(fh)
    nb = len(d['blocks'])
    nby = len(d['bays'])
    w = d['weights']
    slacks = [b['due_date'] - b['release_time'] for b in d['blocks']]
    mean_slack = sum(slacks) / len(slacks) if slacks else 0
    sum_pt = sum(b['processing_time'] for b in d['blocks'])
    name = os.path.basename(f)
    w1 = w["w1"]
    w2 = w["w2"]
    w3 = w["w3"]
    print(f"{name:<20} {nb:>8} {nby:>6} {w1:>6.1f} {w2:>6.1f} {w3:>6.1f} {mean_slack:>12.1f} {sum_pt:>10.1f}")

# Also dump first block and first bay for schema comparison
print()
print("=== Schema detail for prob_1.json ===")
with open('train/prob_1.json') as fh:
    d = json.load(fh)
print(f"Top-level keys: {list(d.keys())}")
print(f"blocks[0] keys: {list(d['blocks'][0].keys())}")
print(f"blocks[0] types:")
for k, v in d['blocks'][0].items():
    if isinstance(v, list):
        print(f"  {k}: list[{type(v[0]).__name__ if v else 'empty'}] len={len(v)}")
    else:
        print(f"  {k}: {type(v).__name__} = {v}")
print(f"bays[0]: {d['bays'][0]}")
print(f"weights: {d['weights']}")
print(f"name: {d.get('name', 'MISSING')}")

# Schema detail for a large problem
large_probs = [f for f in files if len(json.load(open(f))['blocks']) > 200]
if large_probs:
    print(f"\n=== Schema detail for largest problem: {os.path.basename(large_probs[-1])} ===")
    with open(large_probs[-1]) as fh:
        d2 = json.load(fh)
    print(f"n_blocks: {len(d2['blocks'])}")
    print(f"n_bays: {len(d2['bays'])}")
    print(f"blocks[0] keys: {list(d2['blocks'][0].keys())}")
    print(f"bays: {d2['bays']}")
