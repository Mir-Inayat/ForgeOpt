import json
import statistics

with open('diagnostics/z1_30_f1/f1_raw.json') as f:
    data = json.load(f)

# Group by artifact and instance
grouped = {}
for r in data:
    art = r['artifact']
    inst = r['instance']
    if inst not in grouped:
        grouped[inst] = {'Control': [], 'F1_Candidate': []}
    grouped[inst][art].append(r)

cluster_map = {
    'prob_1.json': 'direct-small',
    'prob_2.json': 'direct-small',
    'prob_4.json': 'direct-small',
    'prob_9.json': 'direct-medium',
    'prob_13.json': 'direct-medium',
    'prob_14.json': 'direct-medium',
    'prob_16.json': 'direct-medium',
}

medians = {'Control': {}, 'F1_Candidate': {}}
all_feasible = True
no_deadline_violation = True

for r in data:
    if not r['feasible']:
        all_feasible = False
    # check deadline > 65s (time limit is 60s, plus 5s overhead max)
    if r['elapsed'] > 65.0:
        no_deadline_violation = False

for inst in sorted(grouped.keys()):
    for art in ['Control', 'F1_Candidate']:
        runs = grouped[inst][art]
        if not runs:
            continue
        objs = [r['objective'] for r in runs if r['feasible']]
        if objs:
            medians[art][inst] = statistics.median(objs)

print("--- DIRECT SMALL ---")
small_regression_ok = True
for inst in ['prob_1.json', 'prob_2.json', 'prob_4.json']:
    ctrl = medians['Control'][inst]
    cand = medians['F1_Candidate'][inst]
    delta = (ctrl - cand) / ctrl * 100
    print(f"{inst} (Control={ctrl:.0f}, Cand={cand:.0f}) -> {delta:.2f}% gain")
    # Regression above 3% means Cand > Ctrl * 1.03
    if cand > ctrl * 1.03:
        small_regression_ok = False
        print(f"  REGRESSION > 3% on {inst}!")

print("\n--- DIRECT MEDIUM ---")
med_regression_ok = True
count_2pct = 0
for inst in ['prob_9.json', 'prob_13.json', 'prob_14.json', 'prob_16.json']:
    ctrl = medians['Control'][inst]
    cand = medians['F1_Candidate'][inst]
    delta = (ctrl - cand) / ctrl * 100
    print(f"{inst} (Control={ctrl:.0f}, Cand={cand:.0f}) -> {delta:.2f}% gain")
    if cand > ctrl * 1.03:
        med_regression_ok = False
        print(f"  REGRESSION > 3% on {inst}!")
    if delta >= 2.0:
        count_2pct += 1

print("\n--- RETENTION CRITERIA ---")
print(f"All candidate runs feasible: {all_feasible}")
print(f"No deadline violation: {no_deadline_violation}")
print(f"No direct-small median regression >3%: {small_regression_ok}")
print(f"No direct-medium control regression >3%: {med_regression_ok}")
print(f"Median improvement >=2% on at least 2 direct-medium: {count_2pct >= 2} (found {count_2pct})")

if all_feasible and no_deadline_violation and small_regression_ok and med_regression_ok and (count_2pct >= 2):
    print("\nVERDICT: RETAIN")
else:
    print("\nVERDICT: REJECT")
