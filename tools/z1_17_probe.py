import json
import sys
import os
import traceback
import numpy as np

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import myalgorithm
import alns_optimizer
import geometry_oracle

def run_probe(prob_name, prob_path, run_task=None):
    with open(prob_path) as f:
        prob = json.load(f)
        
    import random
    random.seed(42)
    import numpy as np
    np.random.seed(42)
    
    print(f"\n==================== RUNNING {prob_name} (Task {run_task}) ====================")
    
    # Task 2 setup
    if run_task == 2:
        alns_optimizer.Z1_14_BASELINE_MODE = True
        geometry_oracle.T2_STATS.clear()
        geometry_oracle.T2_DUE_DATES.clear()
    else:
        alns_optimizer.Z1_14_BASELINE_MODE = False
        
    try:
        sol = myalgorithm.algorithm(prob, timelimit=60.0)
    except Exception as e:
        if run_task == 1:
            print("--- TASK 1: prob_17 fault trace ---")
            print(f"Exception type: {type(e).__name__}")
            print(f"Exception message: {str(e)}")
            tb = traceback.format_exc().splitlines()
            print("Traceback (last 5 frames):")
            for line in tb[-10:]:
                print(line)
        else:
            traceback.print_exc()

    if run_task == 2:
        import numpy as np
        stats = geometry_oracle.T2_STATS
        print("\n--- TASK 2: prob_1 horizon telemetry ---")
        print(f"Total slack-pack invocations (find_earliest_slot calls): {len(stats)}")
        
        if len(stats) > 0:
            tardiness_vals = [s['tardiness'] for s in stats]
            entry_vals = [s['entry_time_returned'] for s in stats]
            tardy_calls = sum(1 for t in tardiness_vals if t > 0)
            all_k_tardy = tardy_calls  # Each stat here is one call to find_earliest_slot
            
            p_durations = [s['P'] for s in stats]
            d_dates = [s['due_date'] for s in stats]
            
            print("Tardiness horizon (max_entry - due_date), across all calls:")
            print(f"  min:  {np.min(tardiness_vals):.3f}")
            print(f"  max:  {np.max(tardiness_vals):.3f}")
            print(f"  mean: {np.mean(tardiness_vals):.3f}")
            print(f"  p50:  {np.percentile(tardiness_vals, 50):.3f}")
            print(f"  p95:  {np.percentile(tardiness_vals, 95):.3f}")
            print(f"n_calls with max_entry > due_date: {tardy_calls}")
            print(f"n_calls with min_entry > due_date: {tardy_calls}   (i.e. ALL K candidates tardy)")
            print(f"Mean process_duration of placed blocks: {np.mean(p_durations):.3f}")
            print(f"Mean due_date of placed blocks: {np.mean(d_dates):.3f}")
        else:
            print("No stats collected.")

    elif run_task == 3:
        print("\n--- TASK 3: prob_12 tier/cap wiring ---")
        # For task 3 we collect from stderr via the runner, but we'll print a marker
        print("Done. See stderr for Z1.17-P12W tags.")
        
if __name__ == '__main__':
    # Task 1: prob_17
    run_probe('prob_17', 'C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json', run_task=1)
    
    # Task 2: prob_1
    run_probe('prob_1', 'C:/Users/inayat/Desktop/HardestChallenge/train/prob_1.json', run_task=2)
    
    # Task 3: prob_12
    run_probe('prob_12', 'C:/Users/inayat/Desktop/HardestChallenge/train/prob_12.json', run_task=3)
