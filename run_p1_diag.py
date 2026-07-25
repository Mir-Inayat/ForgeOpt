import sys, os, json
import time

def evaluate_version(version_dir, prob_file):
    # clear sys.modules of project modules to avoid caching
    to_delete = ['myalgorithm', 'alns_optimizer', 'alns_bandit', 'hybrid_engine', 
                 'sequence_packer', 'micro_sa', 'geometry_oracle', 'scheduling_agent', 
                 'baseline_greedy', 'utils']
    for m in list(sys.modules.keys()):
        if m in to_delete:
            del sys.modules[m]
    
    # setup path
    abs_dir = os.path.abspath(version_dir)
    sys.path.insert(0, abs_dir)
    
    try:
        import myalgorithm
        import utils
        
        with open(prob_file, 'r') as f:
            prob_info = json.load(f)
            
        sol = myalgorithm.algorithm(prob_info, timelimit=60.0)  # Use 60s to trigger ALNS
        feas = utils.check_feasibility(prob_info, sol)
        
        sys.path.pop(0)
        
        if feas['feasible']:
            return feas['objective']
        else:
            return "INFEASIBLE"
    except Exception as e:
        sys.path.pop(0)
        return f"ERROR: {e}"

if __name__ == '__main__':
    probs = ['train/prob_1.json']

    for p in probs:
        print(f"\n--- {p} ---")
        
        obj18 = evaluate_version('_temp_v18', p)
        print(f"V18: {obj18}")
        
        obj23 = evaluate_version('_temp_v23', p)
        print(f"V23: {obj23}")
