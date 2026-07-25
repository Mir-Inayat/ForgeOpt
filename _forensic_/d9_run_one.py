import sys
import os
import json
import random
import time as real_time
import traceback
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', required=True)
    parser.add_argument('--instance', required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--replicate', type=int, required=True)
    parser.add_argument('--timelimit', type=float, default=60.0)
    args = parser.parse_args()

    start_wall = real_time.time()
    
    sys.path.insert(0, os.path.abspath(args.version))
    # make sure _forensic_ is also in path
    sys.path.insert(0, os.path.abspath('_forensic_'))

    try:
        with open(args.instance, 'r') as f:
            prob_info = json.load(f)
            
        n_blocks = len(prob_info['blocks'])

        random.seed(args.seed)

        import myalgorithm
        import utils
        import d9_deterministic_clock
        clock = d9_deterministic_clock.patch_clock()
        
        sol = myalgorithm.algorithm(prob_info, timelimit=args.timelimit)
        feas = utils.check_feasibility(prob_info, sol)
        
        elapsed_wall = real_time.time() - start_wall
        
        res = {
            "version": args.version,
            "instance": args.instance,
            "n_blocks": n_blocks,
            "seed": args.seed,
            "replicate": args.replicate,
            "objective": feas['objective'],
            "feasible": feas['feasible'],
            "exception_type": None,
            "exception_message": None,
            "synthetic_clock_calls": clock.calls,
            "synthetic_final_time": clock._time,
            "wall_elapsed_seconds": elapsed_wall
        }
    except Exception as e:
        elapsed_wall = real_time.time() - start_wall
        res = {
            "version": args.version,
            "instance": args.instance,
            "n_blocks": None,
            "seed": args.seed,
            "replicate": args.replicate,
            "objective": None,
            "feasible": False,
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "synthetic_clock_calls": clock.calls if 'clock' in locals() else 0,
            "synthetic_final_time": clock._time if 'clock' in locals() else 0.0,
            "wall_elapsed_seconds": elapsed_wall
        }
        traceback.print_exc(file=sys.stderr)

    print(json.dumps(res))

if __name__ == '__main__':
    main()
