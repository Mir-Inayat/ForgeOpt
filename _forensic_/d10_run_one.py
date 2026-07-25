import sys
import os
import json
import random
import time
import traceback
import hashlib
import argparse
import io

real_wall_now = time.time
real_perf_now = time.perf_counter

class BoundedClock:
    def __init__(self):
        self._time = 0.0
        self.calls = 0
        
    def time(self):
        ret = self._time
        self._time += 1.0
        self.calls += 1
        return ret

def get_canonical_sequence(seed):
    path = f'_forensic_/d10_initial_sequences/seed_{seed}.json'
    with open(path, 'r') as f:
        seq = json.load(f)
    raw_str = json.dumps(seq, separators=(',', ':'))
    h = hashlib.sha256(raw_str.encode('utf-8')).hexdigest()
    return seq, h

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', required=True)
    parser.add_argument('--instance', required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--replicate', type=int, required=True)
    args = parser.parse_args()

    start_wall = real_wall_now()
    
    sys.path.insert(0, os.path.abspath(args.version))

    try:
        with open(args.instance, 'r') as f:
            prob_info = json.load(f)

        random.seed(args.seed)

        import alns_optimizer
        import utils
        
        canonical_sequence, seq_hash = get_canonical_sequence(args.seed)
        
        clock = BoundedClock()
        
        setattr(alns_optimizer, 'time', clock)
        clock.perf_counter = clock.time
        clock.monotonic = clock.time
        
        if 'v23' in args.version:
            optimizer = alns_optimizer.ALNSOptimizer(
                prob_info, 
                use_legacy_selection=True, 
                use_legacy_repair_override=True
            )
        else:
            optimizer = alns_optimizer.ALNSOptimizer(prob_info)
            
        old_stdout = sys.stdout
        sys.stdout = cap_out = io.StringIO()
        
        best_score, best_assigns = optimizer.optimize(time_limit=12.0, initial_sequence=canonical_sequence)
        
        sys.stdout = old_stdout
        out_txt = cap_out.getvalue()
        
        total_iters = None
        for line in out_txt.split('\n'):
            if 'TOTAL_ITERS:' in line:
                total_iters = int(line.split(':')[1].strip())
        
        sol = {"blocks": {}}
        for i, (p, r, o) in enumerate(best_assigns):
            sol["blocks"][f"b{i}"] = {"position": p, "rotation": r, "order": o}
        
        feas = utils.check_feasibility(prob_info, sol)
        
        elapsed_wall = real_wall_now() - start_wall
        
        res = {
            "version": args.version,
            "instance": args.instance,
            "seed": args.seed,
            "replicate": args.replicate,
            "canonical_initial_sequence_sha256": seq_hash,
            "best_score": feas['objective'],
            "feasible": feas['feasible'],
            "exception_type": None,
            "exception_message": None,
            "synthetic_clock_calls": clock.calls,
            "synthetic_final_time": clock._time,
            "physical_wall_seconds": elapsed_wall,
            "total_iters_if_emitted": total_iters
        }
    except Exception as e:
        if 'old_stdout' in locals() and sys.stdout != old_stdout:
            sys.stdout = old_stdout
        elapsed_wall = real_wall_now() - start_wall
        res = {
            "version": args.version,
            "instance": args.instance,
            "seed": args.seed,
            "replicate": args.replicate,
            "canonical_initial_sequence_sha256": seq_hash if 'seq_hash' in locals() else None,
            "best_score": None,
            "feasible": False,
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "synthetic_clock_calls": clock.calls if 'clock' in locals() else 0,
            "synthetic_final_time": clock._time if 'clock' in locals() else 0.0,
            "physical_wall_seconds": elapsed_wall,
            "total_iters_if_emitted": None
        }
        traceback.print_exc(file=sys.stderr)

    print(json.dumps(res))

if __name__ == '__main__':
    main()
