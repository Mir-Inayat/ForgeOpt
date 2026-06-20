import subprocess
import os

versions = ['eval_compare/v1', 'eval_compare/v2', 'eval_compare/v3']
files = ['train1/prob_1.json', 'train1/prob_2.json', 'train2/prob_36.json', 'train2/prob_37.json']
timelimit = 60.0

print(f"{'VERSION':<18} | {'FILE':<15} | {'STATUS':<5} | {'TIME':<6} | {'OBJECTIVE':<12} | {'Z1 (Tardiness)':<14} | {'Z2 (Imbalance)':<14} | {'Z3 (Pref)':<10}", flush=True)
print("-" * 115, flush=True)

for f in files:
    for v in versions:
        cmd = f"docker-compose run --rm ogc2026 /opt/conda/envs/ogc2026/bin/python eval_compare/run_version.py {v} {f} {timelimit}"
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        # Parse the output line that matches our format
        for line in result.stdout.split('\n'):
            if 'eval_compare/v' in line and '|' in line:
                # Pretty print
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 8:
                    print(f"{parts[0]:<18} | {parts[1]:<15} | {parts[2]:<5} | {parts[3]:<6} | {parts[4]:<12} | {parts[5]:<14} | {parts[6]:<14} | {parts[7]:<10}", flush=True)
                else:
                    print(line, flush=True)
