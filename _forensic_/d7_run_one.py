import sys
import os
import json
import random
import time
import traceback
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', required=True)
    parser.add_argument('--instance', required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--timelimit', type=float, default=60.0)
    args = parser.parse_args()

    # Must insert strictly before importing
    sys.path.insert(0, os.path.abspath(args.version))

    try:
        with open(args.instance, 'r') as f:
            prob_info = json.load(f)
            
        n_blocks = len(prob_info['blocks'])

        # Seed right before imports
        random.seed(args.seed)

        import myalgorithm
        import utils
        
        start = time.time()
        sol = myalgorithm.algorithm(prob_info, timelimit=args.timelimit)
        feas = utils.check_feasibility(prob_info, sol)
        elapsed = time.time() - start
        
        res = {
            "version": args.version,
            "instance": args.instance,
            "n_blocks": n_blocks,
            "seed": args.seed,
            "objective": feas['objective'],
            "feasible": feas['feasible'],
            "elapsed_seconds": elapsed,
            "exception_type": None,
            "exception_message": None
        }
    except Exception as e:
        res = {
            "version": args.version,
            "instance": args.instance,
            "n_blocks": None,
            "seed": args.seed,
            "objective": None,
            "feasible": False,
            "elapsed_seconds": 0.0,
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        traceback.print_exc(file=sys.stderr)

    print(json.dumps(res))

if __name__ == '__main__':
    main()
