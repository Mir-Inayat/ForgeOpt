import time
import math
import random
import os
import sys
import json

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import myalgorithm
import alns_optimizer
from geometry_oracle import ShapeCacher
import sequence_packer

def run_validation(prob_path, timelimit, prob_name):
    # Reset ALNS Optimizer metrics
    # We will hook optimize to get iterations and timers
    orig_optimize = alns_optimizer.ALNSOptimizer.optimize
    
    iters_total = 0
    t_repair_total = 0.0
    
    # Also hook slack pack repair to get time and count
    slack_calls = 0
    t_slack_total = 0.0
    
    orig_slack = alns_optimizer.alns_slack_pack_repair
    def hooked_slack(*args, **kwargs):
        nonlocal slack_calls, t_slack_total
        slack_calls += 1
        t0 = time.time()
        res = orig_slack(*args, **kwargs)
        t_slack_total += (time.time() - t0)
        return res
    alns_optimizer.alns_slack_pack_repair = hooked_slack
    
    def hooked_optimize(self, time_limit=290.0, initial_sequence=None):
        nonlocal iters_total, t_repair_total
        
        # We need to extract iter count from self somehow after it finishes.
        # It's easier to just hook the repair call internally, but we can't easily hook everything without rewriting.
        # Let's intercept mutate_sequence instead!
        pass
        
    # We will rewrite mutate_sequence to track t_repair and iters
    orig_mutate_sequence = alns_optimizer.ALNSOptimizer.mutate_sequence
    
    mutate_calls = 0
    def hooked_mutate(self, seq, assigns, cacher):
        nonlocal mutate_calls, t_repair_total
        mutate_calls += 1 # 1 mutate per iter
        t0 = time.time()
        res = orig_mutate_sequence(self, seq, assigns, cacher)
        t_repair_total += (time.time() - t0)
        return res
    alns_optimizer.ALNSOptimizer.mutate_sequence = hooked_mutate
    
    # We also need n_candidates_evaluated and n_candidates_accepted!
    n_candidates_evaluated = 0
    n_candidates_accepted = 0
    
    orig_find_delayed = alns_optimizer._find_delayed_placement
    def hooked_find_delayed(*args, **kwargs):
        nonlocal n_candidates_evaluated, n_candidates_accepted
        # args: bid, block, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry
        # To get n_candidates_evaluated, we must hook candidate_positions_fn or just run it and add to count?
        # That's too invasive. Let's just hook it manually.
        pass
    
    # Let's replace _find_delayed_placement to count candidates!
    def counting_find_delayed(bid, block, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry):
        nonlocal n_candidates_evaluated, n_candidates_accepted
        prefs = block.get("bay_preferences", [0] * len(bays))
        P = float(block["processing_time"])
        n_orient = len(block["shape"])

        bay_order = sorted(range(len(bays)), key=lambda j: -prefs[j])
        best, best_key = None, None

        for bay_id in bay_order:
            bay = bays[bay_id]
            pref = prefs[bay_id]
            if best_key is not None and -pref > best_key[0]:
                break

            oracle = oracles[bay_id]
            
            placed_area = sum(
                (pb["bbox"][2] - pb["bbox"][0]) * (pb["bbox"][3] - pb["bbox"][1])
                for pb in oracle.placed_blocks
            )
            bay_area = bay["width"] * bay["height"]
            if bay_area > 0 and placed_area / bay_area > 0.95:
                alns_optimizer.n_bays_skipped_fastreject += 1
                continue
            
            for oi in range(n_orient):
                shape = shape_cacher.get_shape(bid, oi)
                bbox = shape["bbox"]
                eff_w = math.ceil(-bbox[0] - 1e-6) + bbox[2]
                eff_h = math.ceil(-bbox[1] - 1e-6) + bbox[3]
                if eff_w > bay["width"] + 1e-6 or eff_h > bay["height"] + 1e-6:
                    continue

                positions = candidate_positions_fn(bay["width"], bay["height"], oracle.placed_blocks, bbox)
                if len(positions) > alns_optimizer.SLACK_PACK_MAX_CANDIDATES_PER_BLOCK:
                    positions = sorted(positions, key=lambda p: p[0] + p[1])
                    positions = positions[:alns_optimizer.SLACK_PACK_MAX_CANDIDATES_PER_BLOCK]
                
                for cx, cy in positions:
                    n_candidates_evaluated += 1
                    entry_t, exit_t = oracle.find_earliest_slot(bid, cx, cy, oi, earliest_entry, P)
                    if entry_t is None:
                        continue
                    key = (-pref, entry_t)
                    if best_key is None or key < best_key:
                        best_key, best = key, (bay_id, cx, cy, oi, entry_t, exit_t)
        if best is not None:
            pass # wait, acceptance is when it's returned and used. 
                 # But it's returned to slack_pack_repair_core which accepts it.
        return best
    
    alns_optimizer._find_delayed_placement = counting_find_delayed
    
    orig_slack_core = alns_optimizer.slack_pack_repair_core
    def hooked_slack_core(*args, **kwargs):
        nonlocal n_candidates_accepted
        failed = orig_slack_core(*args, **kwargs)
        # Unfortunately, the original slack_core modifies assignments. We can't easily count here unless we wrap it fully.
        # But wait, we can just look at how many blocks were successfully placed by comparing length of removed_ids and failed.
        removed_ids = kwargs.get('removed_ids', args[0])
        n_candidates_accepted += (len(removed_ids) - len(failed))
        return failed
    
    alns_optimizer.slack_pack_repair_core = hooked_slack_core

    
    # Run
    print(f"--- RUNNING {prob_name} ---")
    alns_optimizer.n_bays_skipped_fastreject = 0
    with open(prob_path) as f:
        prob = json.load(f)
    
    import random, numpy
    random.seed(42)
    numpy.random.seed(42)
    
    myalgorithm.algorithm(prob, timelimit=timelimit)
    
    print(f"Iterations (mutate calls): {mutate_calls}")
    print(f"t_repair (cumulative): {t_repair_total:.3f}s")
    print(f"alns_slack_pack_repair cumulative time: {t_slack_total:.3f}s")
    print(f"alns_slack_pack_repair call count: {slack_calls}")
    print(f"n_candidates_evaluated: {n_candidates_evaluated}")
    print(f"n_candidates_accepted: {n_candidates_accepted}")
    print(f"n_bays_skipped_fastreject: {alns_optimizer.n_bays_skipped_fastreject}")
    
    # Restore hooks
    alns_optimizer.alns_slack_pack_repair = orig_slack
    alns_optimizer.ALNSOptimizer.mutate_sequence = orig_mutate_sequence
    alns_optimizer._find_delayed_placement = orig_find_delayed
    alns_optimizer.slack_pack_repair_core = orig_slack_core


if __name__ == '__main__':
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json', 60.0, 'prob_17 (Tier C)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_18.json', 60.0, 'prob_18 (Tier C)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_19.json', 60.0, 'prob_19 (Tier C)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train/prob_12.json', 60.0, 'prob_12 (Tier B)')
    run_validation('C:/Users/inayat/Desktop/HardestChallenge/train2/prob_5.json', 60.0, 'prob_5 (Tier A)')
