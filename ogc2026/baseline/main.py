import argparse
import json
import time
import random
from alns_optimizer import ALNSOptimizer

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--problem", type=str, required=True, help="Path to problem JSON")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--legacy-selection", action="store_true", default=False,
                        help="Disable Bandit and use Phase 1 selection logic.")
    parser.add_argument("--no-legacy-repair-override", action="store_true",
                        help="Disable n>150 forced-greedy override.")
    parser.add_argument("--bandit-telemetry", type=str, default=None,
                        help="Path prefix for bandit trace JSONL output.")
    parser.add_argument("--bandit-lambda", type=float, default=0.05)
    parser.add_argument("--bandit-C", type=float, default=1.0)
    parser.add_argument("--no-bandit-time-normalize", action="store_false", dest="bandit_time_normalize",
                        help="Disable time-normalized reward (Option C).")
    parser.add_argument("--no-bandit-asymmetric-prior", action="store_false", dest="bandit_asymmetric_prior",
                        help="Disable size-gated asymmetric optimistic prior for repair bandit.")
    parser.add_argument("--bandit-legacy-repair-override", action="store_true",
                        help="Force greedy repair on large problems (Condition 5).")
    parser.add_argument("--bandit-condition-label", type=str, default=None,
                        help="Label for telemetry logging.")
    parser.add_argument("--time-limit", type=float, default=300.0, help="Time limit for optimization")
    
    parser.add_argument("--auto-dispatch", action="store_true", default=True,
                        help="Enable size-tiered strategy dispatch (default: True)")
    parser.add_argument("--no-auto-dispatch", action="store_false", dest="auto_dispatch",
                        help="Disable size-tiered strategy dispatch")
    
    parser.set_defaults(bandit_time_normalize=True, bandit_asymmetric_prior=True, auto_dispatch=True)
    args = parser.parse_args()

    random.seed(args.seed)

    with open(args.problem) as f:
        prob = json.load(f)
        
    if args.auto_dispatch:
        if args.time_limit > 300:
            args.legacy_selection = False
            args.bandit_time_normalize = True
            args.bandit_asymmetric_prior = True
            print(f"[DISPATCH] Budget {args.time_limit}s > 300s: Routing to UCB1 (optC) Engine")
        else:
            args.legacy_selection = True
            print(f"[DISPATCH] Budget {args.time_limit}s <= 300s: Routing to Legacy Roulette Engine")

    optimizer = ALNSOptimizer(
        prob,
        bandit_asymmetric_prior=args.bandit_asymmetric_prior,
        bandit_legacy_repair_override_flag=args.bandit_legacy_repair_override
    )
    optimizer.use_legacy_selection = args.legacy_selection
    optimizer.use_legacy_repair_override = not args.no_legacy_repair_override
    optimizer.bandit_lam = args.bandit_lambda
    optimizer.bandit_C = args.bandit_C
    optimizer.bandit_time_normalize = args.bandit_time_normalize
    optimizer.bandit_asymmetric_prior = args.bandit_asymmetric_prior
    optimizer.bandit_legacy_repair_override_flag = args.bandit_legacy_repair_override
    
    if args.bandit_telemetry:
        import os, pathlib
        path = f"{args.bandit_telemetry}_{args.problem.replace('/', '_').replace('\\', '_')}.jsonl"
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        optimizer._bandit_trace_fh = open(path, "w")

    score, assigns = optimizer.optimize(time_limit=args.time_limit)
    print(f"FINAL_SCORE: {score}")

if __name__ == '__main__':
    main()
