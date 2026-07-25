import sys, os, json, time, subprocess, shutil, csv

scratch_a = '_forensic_/scratch_3b_before'
scratch_b = '_forensic_/scratch_3b_move3b'

for d in [scratch_a, scratch_b]:
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree('ogc2026/baseline', d)

# Arm A gets the pre-Move3b myalgorithm (Behemoth-locked)
shutil.copy('_forensic_/move3b_before_myalgorithm.py', os.path.join(scratch_a, 'myalgorithm.py'))

print('Scratch directories ready.')

csv_path = '_forensic_/move3b_results.csv'
with open(csv_path, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['arm', 'instance', 'n_blocks', 'objective', 'feasible', 'elapsed_time', 'exception_status'])

for arm, d in [('A_Before', scratch_a), ('B_Move3b', scratch_b)]:
    for inst in ['train/prob_17.json']:
        runner = f"""
import sys, os, json, time, random
sys.path.insert(0, os.path.abspath(r"{d}"))
import myalgorithm
import utils

with open(r"{inst}", "r") as f:
    prob_info = json.load(f)

random.seed(42)
start = time.time()
try:
    sol = myalgorithm.algorithm(prob_info, timelimit=60.0)
    elapsed = time.time() - start
    feas = utils.check_feasibility(prob_info, sol)
    print(json.dumps({{"obj": feas["objective"], "feas": feas["feasible"], "elapsed": elapsed, "exc": "None"}}))
except Exception as e:
    elapsed = time.time() - start
    print(json.dumps({{"obj": None, "feas": False, "elapsed": elapsed, "exc": type(e).__name__ + ": " + str(e)[:200]}}))
"""
        runner_path = '_forensic_/_runner_temp.py'
        with open(runner_path, 'w') as f:
            f.write(runner)
        
        print(f'Running {arm} on {inst}...', flush=True)
        proc = subprocess.run([sys.executable, runner_path], capture_output=True, text=True, timeout=120)
        print('STDOUT tail:', proc.stdout[-500:] if proc.stdout else 'EMPTY')
        if proc.stderr:
            print('STDERR tail:', proc.stderr[-300:])
        try:
            res_line = proc.stdout.strip().split('\n')[-1]
            res = json.loads(res_line)
            with open(csv_path, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([arm, inst, 300, res['obj'], res['feas'], res['elapsed'], res['exc']])
        except Exception as e:
            with open(csv_path, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([arm, inst, 300, None, False, -1.0, f'RunError: {e}'])

print('Done.')
print()
with open(csv_path, 'r') as f:
    print(f.read())
