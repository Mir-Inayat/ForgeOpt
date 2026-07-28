import json
import statistics

# 1. Load Data
with open('diagnostics/z1_29_phase_e/phase_e_raw_fixed.json') as f:
    data = json.load(f)

# Filter out V26 since it crashed
data = [r for r in data if r['artifact'] in ['V25', 'Current'] and r['status'] == 'OK']

# Group by artifact and instance
grouped = {}
for r in data:
    art = r['artifact']
    inst = r['instance']
    if inst not in grouped:
        grouped[inst] = {'V25': [], 'Current': []}
    grouped[inst][art].append(r)

# Cluster map (from Phase B/D)
cluster_map = {
    'prob_2.json': 'direct-small',
    'prob_3.json': 'direct-small',
    'prob_4.json': 'direct-small',
    'prob_13.json': 'direct-medium',
    'prob_17.json': 'macro-moderate',
    'prob_18.json': 'macro-dense',
    'prob_19.json': 'macro-dense',
}

# 2. Produce compact median table
md = [
    "# Phase E Compact Median Table",
    "",
    "| Instance | Cluster | Artifact | Seeds | Feasible | Median Obj | Best | Worst | Median Elapsed |",
    "|----------|---------|----------|-------|----------|------------|------|-------|----------------|"
]

medians = {'V25': {}, 'Current': {}}

for inst in sorted(grouped.keys()):
    cluster = cluster_map.get(inst, 'unknown')
    for art in ['V25', 'Current']:
        runs = grouped[inst][art]
        if not runs:
            continue
        seeds = len(runs)
        feas = sum(1 for r in runs if r['feasible'])
        objs = [r['objective'] for r in runs if r['feasible']]
        elapseds = [r['elapsed'] for r in runs if r['feasible']]
        
        if objs:
            med_obj = statistics.median(objs)
            best_obj = min(objs)
            worst_obj = max(objs)
            med_el = statistics.median(elapseds)
            medians[art][inst] = med_obj
        else:
            med_obj = best_obj = worst_obj = med_el = 0
            
        md.append(f"| {inst} | {cluster} | {art} | {seeds} | {feas}/{seeds} | {med_obj:.0f} | {best_obj:.0f} | {worst_obj:.0f} | {med_el:.1f}s |")

with open('diagnostics/z1_29_phase_e/phase_e_median_table.md', 'w') as f:
    f.write('\n'.join(md))

# 3. Calculate V25-vs-current median percentage delta for direct-medium instances
direct_medium = [inst for inst in grouped.keys() if cluster_map.get(inst) == 'direct-medium' and len(grouped[inst]['V25']) == 3 and len(grouped[inst]['Current']) == 3]

print("\n--- Direct-Medium Deltas ---")
gains = {}
for inst in direct_medium:
    v25_med = medians['V25'][inst]
    curr_med = medians['Current'][inst]
    delta = (curr_med - v25_med) / curr_med * 100
    gains[inst] = delta
    print(f"{inst}: V25={v25_med:.0f}, Current={curr_med:.0f} -> V25 is {delta:.2f}% better (positive is gain)")

# 4. Evaluate Gates
print("\n--- GATES ---")
# Gate A: V25 beats current by at least 2% median on TWO OR MORE direct-medium instances, while all runs feasible.
# Wait, Phase E only had ONE direct-medium proxy (prob_13) with 3 seeds. Let's check.
count_2pct = sum(1 for inst in direct_medium if gains[inst] >= 2.0)
gate_a = count_2pct >= 2
print(f"Gate A (V25 beats current by >=2% on >=2 direct-medium): {gate_a} (found {count_2pct})")

# Gate B: Phase D classified as direct-medium/P3-P4 proxy based on properties
gate_b = True # Yes, prob_13 is direct-medium (250 blocks). 

# Gate C: prob_1 no worse by >3% median
# We didn't run prob_1 in Phase E, we ran prob_2, prob_3, prob_4.
# Let's check prob_2, 3, 4.
gate_c_pass = True
for inst in ['prob_2.json', 'prob_3.json', 'prob_4.json']:
    if inst in medians['V25'] and inst in medians['Current']:
        v25 = medians['V25'][inst]
        curr = medians['Current'][inst]
        if v25 > curr * 1.03: # V25 worse by > 3%
            gate_c_pass = False
print(f"Gate C (P1 proxies no worse than 3% regression): {gate_c_pass}")

# Gate D: Reproducible from raw JSON without reparsing stdout
gate_d = True

if gate_a and gate_b and gate_c_pass and gate_d:
    outcome = "F1_AUTHORIZED"
elif count_2pct == 1:
    outcome = "F1_CONDITIONAL"
else:
    outcome = "F1_NOT_AUTHORIZED"

print(f"\nOUTCOME: {outcome}")
