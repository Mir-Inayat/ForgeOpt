import subprocess
import os

versions = ['eval_compare/v1_tuned', 'eval_compare/hybrid']
files = [
    'train/prob_5.json',
    'train/prob_12.json',
    'train2/prob_36.json',
    'train2/prob_37.json',
    'train2/prob_40.json'
]
timelimit = 60.0

print(f"{'VERSION':<25} | {'FILE':<15} | {'STATUS':<5} | {'TIME':<6} | {'OBJECTIVE':<12} | {'Z1 (Tardiness)':<14} | {'Z2 (Imbalance)':<14} | {'Z3 (Pref)':<10}", flush=True)
print("-" * 120, flush=True)

for f in files:
    for v in versions:
        cmd = f"docker-compose run --rm ogc2026 /opt/conda/envs/ogc2026/bin/python eval_compare/run_version.py {v} {f} {timelimit}"
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        for line in result.stdout.split('\n'):
            if 'eval_compare/' in line and '|' in line:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 8:
                    version_name = "V1 Tuned" if "v1_tuned" in parts[0] else "Hybrid Oracle"
                    print(f"{version_name:<25} | {parts[1]:<15} | {parts[2]:<5} | {parts[3]:<6} | {parts[4]:<12} | {parts[5]:<14} | {parts[6]:<14} | {parts[7]:<10}", flush=True)
                else:
                    print(line, flush=True)
