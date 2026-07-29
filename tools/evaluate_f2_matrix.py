import json
import statistics

with open('diagnostics/z1_31_f2/f2_raw.json') as f:
    data = json.load(f)

grouped = {}
for r in data:
    mode = r['mode']
    inst = r['instance']
    if inst not in grouped:
        grouped[inst] = {'F1_Control': [], 'F2_2w': [], 'F2_4w': []}
    grouped[inst][mode].append(r)

all_feasible = True
no_deadline_violation = True
no_crashes = True

for r in data:
    if r['status'] != 'OK':
        no_crashes = False
    if not r.get('feasible', False):
        all_feasible = False
    if r.get('elapsed', 0) > 65.0:
        no_deadline_violation = False

medians = {'F1_Control': {}, 'F2_2w': {}, 'F2_4w': {}}

for inst in sorted(grouped.keys()):
    for mode in ['F1_Control', 'F2_2w', 'F2_4w']:
        runs = grouped[inst][mode]
        objs = [r['objective'] for r in runs if r.get('feasible')]
        if objs:
            medians[mode][inst] = statistics.median(objs)

print("--- DIRECT SMALL BYPASS ---")
small_regression_ok = True
for inst in ['prob_4.json']:
    ctrl = medians['F1_Control'][inst]
    cand2 = medians['F2_2w'][inst]
    cand4 = medians['F2_4w'][inst]
    
    print(f"{inst} (Ctrl={ctrl:.0f}, 2w={cand2:.0f}, 4w={cand4:.0f})")
    if cand2 > ctrl * 1.03 or cand4 > ctrl * 1.03:
        small_regression_ok = False
        print("  REGRESSION > 3%!")

print("\n--- DIRECT MEDIUM ---")
count_2pct_2w = 0
count_2pct_4w = 0
for inst in ['prob_9.json', 'prob_13.json', 'prob_14.json', 'prob_16.json']:
    ctrl = medians['F1_Control'][inst]
    cand2 = medians['F2_2w'][inst]
    cand4 = medians['F2_4w'][inst]
    
    gain2 = (ctrl - cand2) / ctrl * 100
    gain4 = (ctrl - cand4) / ctrl * 100
    print(f"{inst} (Ctrl={ctrl:.0f}, 2w={cand2:.0f} [{gain2:.2f}%], 4w={cand4:.0f} [{gain4:.2f}%])")
    
    if gain2 >= 2.0:
        count_2pct_2w += 1
    if gain4 >= 2.0:
        count_2pct_4w += 1

print("\n--- RETENTION CRITERIA ---")
print(f"All runs feasible: {all_feasible}")
print(f"No deadline violation: {no_deadline_violation}")
print(f"No systematic crashes: {no_crashes}")
print(f"No direct-small bypass regression >3%: {small_regression_ok}")
print(f"Median improvement >=2% on at least 2 instances (2w): {count_2pct_2w >= 2} (found {count_2pct_2w})")
print(f"Median improvement >=2% on at least 2 instances (4w): {count_2pct_4w >= 2} (found {count_2pct_4w})")

valid = all_feasible and no_deadline_violation and no_crashes and small_regression_ok

if not valid:
    print("\nVERDICT: REJECT (Safety criteria failed)")
elif count_2pct_4w >= count_2pct_2w and count_2pct_4w >= 2:
    print("\nVERDICT: RETAIN 4-WORKER MODE")
elif count_2pct_2w >= 2:
    print("\nVERDICT: RETAIN 2-WORKER MODE")
else:
    print("\nVERDICT: REJECT (Insufficient improvement)")
