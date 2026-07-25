import json, os, glob

sizes = {}
for folder in ['train', 'train2']:
    for f in glob.glob(os.path.join(folder, 'prob_*.json')):
        with open(f) as fh:
            p = json.load(fh)
        n = len(p['blocks'])
        name = os.path.basename(f)
        sizes[name] = n

for name, n in sorted(sizes.items(), key=lambda x: x[1]):
    print(f"{name}: {n} blocks")
