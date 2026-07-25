import sys
import os
import json
import random

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()

    sys.path.insert(0, os.path.abspath('_temp_v18'))
    
    with open('train/prob_1.json', 'r') as f:
        prob_info = json.load(f)

    random.seed(args.seed)

    import myalgorithm
    import alns_optimizer

    # Mock ALNSOptimizer to capture initial_sequence
    class MockALNSOptimizer:
        def __init__(self, *args, **kwargs):
            pass
        def optimize(self, time_limit, initial_sequence=None):
            os.makedirs('_forensic_/d10_initial_sequences', exist_ok=True)
            with open(f'_forensic_/d10_initial_sequences/seed_{args.seed}.json', 'w') as f:
                json.dump(initial_sequence, f)
            print("Canonical sequence saved!")
            sys.exit(0)

    alns_optimizer.ALNSOptimizer = MockALNSOptimizer
    
    try:
        myalgorithm.algorithm(prob_info, timelimit=60.0)
    except SystemExit:
        pass

if __name__ == '__main__':
    main()
