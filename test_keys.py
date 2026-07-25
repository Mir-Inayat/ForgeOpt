import json, glob

f = open('train/prob_1.json')
data = json.load(f)
print('Top-level keys and types:')
for k, v in data.items():
    print(f'- {k}: {type(v).__name__}')
    if isinstance(v, list) and len(v) > 0:
        if isinstance(v[0], dict):
            print(f'  - List of dicts, keys in first item: {list(v[0].keys())}')
    elif isinstance(v, dict):
        print(f'  - Dict keys: {list(v.keys())}')

print('\nBlock counts across all train/prob_*.json:')
for path in sorted(glob.glob('train/prob_*.json'), key=lambda x: int(x.split('_')[-1].split('.')[0])):
    d = json.load(open(path))
    b = d.get('blocks')
    print(f'{path}: {len(b) if b else 0} blocks')
