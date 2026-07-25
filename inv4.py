import json, glob

time_vars = set()
max_time = 0.0

for path in sorted(glob.glob('train/prob_*.json')):
    d = json.load(open(path))
    for b in d['blocks']:
        rt = b['release_time']
        dd = b['due_date']
        pt = b['processing_time']
        
        # Check types
        time_vars.add(type(rt).__name__)
        time_vars.add(type(dd).__name__)
        time_vars.add(type(pt).__name__)
        
        max_time = max(max_time, rt + pt, dd)

print(f"Time types used: {time_vars}")
print(f"Max time (exit_time or due_date) across all problems: {max_time}")
