import json
import statistics

with open('diagnostics/z1_31_f2_180s/f2_180s_raw.json') as f:
    data = json.load(f)

grouped = {}
for r in data:
    mode = r['mode']
    inst = r['instance']
    if inst not in grouped:
        grouped[inst] = {'F1_Control': [], 'F2_2w': [], 'F2_4w': []}
    grouped[inst][mode].append(r)

medians = {'F1_Control': {}, 'F2_2w': {}, 'F2_4w': {}}

for inst in sorted(grouped.keys()):
    for mode in ['F1_Control', 'F2_2w', 'F2_4w']:
        runs = grouped[inst][mode]
        objs = [r['objective'] for r in runs if r.get('feasible')]
        if objs:
            medians[mode][inst] = statistics.median(objs)

print("\n--- DIRECT MEDIUM 180s ---")
for inst in ['prob_13.json', 'prob_16.json']:
    ctrl = medians['F1_Control'][inst]
    cand2 = medians['F2_2w'][inst]
    cand4 = medians['F2_4w'][inst]
    
    gain2 = (ctrl - cand2) / ctrl * 100
    gain4 = (ctrl - cand4) / ctrl * 100
    print(f"{inst} (Ctrl={ctrl:.0f}, 2w={cand2:.0f} [{gain2:.2f}%], 4w={cand4:.0f} [{gain4:.2f}%])")

