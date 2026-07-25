import json, glob, os

files = sorted(glob.glob('train/prob_*.json'))
print("Training set n_blocks distribution:")
for f in files:
    with open(f) as fh:
        d = json.load(fh)
    nb = len(d['blocks'])
    nby = len(d["bays"])
    name = d.get('name', os.path.basename(f))
    print("  %s: %d blocks, %d bays" % (name, nb, nby))

print()
print("V22a dispatch tier mapping:")
print("  n_blocks <= 150: LEGACY_TIER_A")
print("  n_blocks > 150:  BANDIT_DESTROY_ONLY_TIER_B")
print()
print("Portal time budgets (from submission results):")
print("  P1: 60s, P2: 120s, P3: 300s, P4: 600s, P5: 1200s, P6: 1800s")
print()

# Group training probs by n_blocks
from collections import defaultdict
groups = defaultdict(list)
for f in files:
    with open(f) as fh:
        d = json.load(fh)
    nb = len(d['blocks'])
    groups[nb].append(d.get('name', os.path.basename(f)))

print("Training problems grouped by n_blocks:")
for nb in sorted(groups.keys()):
    print("  %d blocks: %s" % (nb, ", ".join(groups[nb])))
