import os
import sys
import json
import time
import random
import traceback
import csv

def run_test(version_dir, instance_path, seed, timelimit=60.0):
    for m in list(sys.modules.keys()):
        if m in ['myalgorithm', 'alns_optimizer', 'alns_bandit', 'hybrid_engine', 'sequence_packer', 'micro_sa', 'geometry_oracle', 'scheduling_agent', 'baseline_greedy', 'utils']:
            del sys.modules[m]
    
    sys.path.insert(0, os.path.abspath(version_dir))
    import myalgorithm
    import utils
    
    with open(instance_path, 'r') as f:
        prob_info = json.load(f)
        
    random.seed(seed)
    
    start_time = time.time()
    try:
        sol = myalgorithm.algorithm(prob_info, timelimit=timelimit)
        feas = utils.check_feasibility(prob_info, sol)
        obj = feas['objective']
        is_feas = feas['feasible']
        exc = None
        tb = None
    except Exception as e:
        obj = None
        is_feas = False
        exc = type(e).__name__ + ": " + str(e)
        tb = traceback.format_exc()
    
    elapsed = time.time() - start_time
    sys.path.pop(0)
    return obj, is_feas, elapsed, exc, tb

def discover_instances():
    instances = []
    for i in range(1, 100):
        path = f'train/prob_{i}.json'
        if os.path.exists(path):
            with open(path) as f:
                data = json.load(f)
                n = len(data['blocks'])
                if n <= 150:
                    instances.append((path, n))
    return instances

def main():
    instances = discover_instances()
    seeds = [42, 314159, 20260708]
    
    csv_file = open('_forensic_d6_results.csv', 'w', newline='')
    writer = csv.writer(csv_file)
    writer.writerow([
        'instance', 'n_blocks', 'seed', 'run_order',
        'v18_objective', 'v23zip_objective',
        'absolute_delta', 'percent_delta',
        'v18_feasible', 'v23zip_feasible',
        'v18_elapsed_seconds', 'v23zip_elapsed_seconds',
        'v18_exception', 'v23zip_exception'
    ])
    
    print("instance | n_blocks | seed | run_order | v18_objective | v23zip_objective | absolute_delta | percent_delta | v18_feasible | v23zip_feasible | v18_elapsed_seconds | v23zip_elapsed_seconds")
    
    run_idx = 0
    
    for inst, n in instances:
        for s in seeds:
            # Alternating order
            if run_idx % 2 == 0:
                run_order = "V18_first"
                obj18, feas18, elap18, exc18, tb18 = run_test('_temp_v18', inst, s)
                obj23, feas23, elap23, exc23, tb23 = run_test('_forensic_v23_zip', inst, s)
            else:
                run_order = "V23zip_first"
                obj23, feas23, elap23, exc23, tb23 = run_test('_forensic_v23_zip', inst, s)
                obj18, feas18, elap18, exc18, tb18 = run_test('_temp_v18', inst, s)
                
            run_idx += 1
            
            delta = 0 if obj18 == obj23 else (abs(obj18 - obj23) if obj18 and obj23 else float('inf'))
            p_delta = 0 if delta == 0 else (delta / obj18 * 100 if obj18 else float('inf'))
            
            row = [
                inst, n, s, run_order,
                obj18, obj23, delta, p_delta,
                feas18, feas23, elap18, elap23,
                exc18 or "", exc23 or ""
            ]
            writer.writerow(row)
            csv_file.flush()
            
            print(f"{inst} | {n} | {s} | {run_order} | {obj18} | {obj23} | {delta} | {p_delta:.2f}% | {feas18} | {feas23} | {elap18:.2f}s | {elap23:.2f}s")
            
            if delta != 0 or feas18 != feas23 or exc18 or exc23 or elap18 > 75.0 or elap23 > 75.0:
                print("\nHALT: DIVERGENCE DETECTED")
                print("Failed Row:", row)
                if exc18:
                    print("\n--- V18 Traceback ---")
                    print(tb18)
                if exc23:
                    print("\n--- V23 Traceback ---")
                    print(tb23)
                
                print("\n--- Re-running failing pair in reversed A/B order ---")
                if run_order == "V18_first":
                    print("Running V23zip first, then V18...")
                    robj23, rfeas23, relap23, rexc23, _ = run_test('_forensic_v23_zip', inst, s)
                    robj18, rfeas18, relap18, rexc18, _ = run_test('_temp_v18', inst, s)
                else:
                    print("Running V18 first, then V23zip...")
                    robj18, rfeas18, relap18, rexc18, _ = run_test('_temp_v18', inst, s)
                    robj23, rfeas23, relap23, rexc23, _ = run_test('_forensic_v23_zip', inst, s)
                    
                rdelta = 0 if robj18 == robj23 else (abs(robj18 - robj23) if robj18 and robj23 else float('inf'))
                print(f"RERUN RESULT: V18 obj={robj18} feas={rfeas18} | V23 obj={robj23} feas={rfeas23} | delta={rdelta}")
                
                sys.exit(1)
                
    print(f"D6 PASS — exact V18 parity across {run_idx} completed instance-seed pairs")
    
if __name__ == '__main__':
    main()
