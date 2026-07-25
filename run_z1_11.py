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

# --- Q2 Instrumentation Counters/Timers ---
n_destroyed_blocks_processed = 0
n_candidates_evaluated = 0
n_candidates_accepted = 0

t_candidate_gen = 0.0
t_feasibility_check = 0.0
t_slack_scoring = 0.0
t_commit = 0.0

orig_find_delayed_placement = alns_optimizer._find_delayed_placement

def hooked_find_delayed_placement(bid, block, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry):
    global n_candidates_evaluated, t_candidate_gen, t_feasibility_check, t_slack_scoring
    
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
        for oi in range(n_orient):
            shape = shape_cacher.get_shape(bid, oi)
            bbox = shape["bbox"]
            eff_w = math.ceil(-bbox[0] - 1e-6) + bbox[2]
            eff_h = math.ceil(-bbox[1] - 1e-6) + bbox[3]
            if eff_w > bay["width"] + 1e-6 or eff_h > bay["height"] + 1e-6:
                continue

            t0 = time.time()
            positions = candidate_positions_fn(bay["width"], bay["height"], oracle.placed_blocks, bbox)
            t_candidate_gen += (time.time() - t0)
            
            for cx, cy in positions:
                n_candidates_evaluated += 1
                
                t0 = time.time()
                entry_t, exit_t = oracle.find_earliest_slot(bid, cx, cy, oi, earliest_entry, P)
                t_feasibility_check += (time.time() - t0)
                
                if entry_t is None:
                    continue
                
                t0 = time.time()
                key = (-pref, entry_t)
                if best_key is None or key < best_key:
                    best_key, best = key, (bay_id, cx, cy, oi, entry_t, exit_t)
                t_slack_scoring += (time.time() - t0)
                
    return best

alns_optimizer._find_delayed_placement = hooked_find_delayed_placement

# Hook slack_pack_repair_core to intercept the commit
orig_slack_pack_repair_core = alns_optimizer.slack_pack_repair_core

def hooked_slack_pack_repair_core(removed_ids, assignments, blocks, bays, oracles, candidate_positions_fn, shape_cacher, delay_ratio, fallback_to_earliest, rnd_state):
    global n_destroyed_blocks_processed, n_candidates_accepted, t_commit
    
    def slack_budget(bid):
        b = blocks[bid]
        return b["due_date"] - b.get("release_time", 0.0) - b["processing_time"]

    order = sorted(removed_ids, key=slack_budget)
    failed = []

    for bid in order:
        n_destroyed_blocks_processed += 1
        
        b = blocks[bid]
        R = float(b.get("release_time", 0.0))
        P = float(b["processing_time"])
        D = float(b["due_date"])
        S_budget = max(D - R - P, 0.0)

        delta_cap = int(math.floor(delay_ratio * S_budget))
        delta = rnd_state.randint(0, delta_cap) if delta_cap > 0 else 0
        target_entry = R + delta

        placement = alns_optimizer._find_delayed_placement(bid, b, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry=target_entry)

        if placement is None and fallback_to_earliest and delta > 0:
            placement = alns_optimizer._find_delayed_placement(bid, b, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry=R)

        if placement is None:
            failed.append(bid)
            continue

        t0 = time.time()
        bay_id, cx, cy, oi, entry_t, exit_t = placement
        oracles[bay_id].add_block(bid, cx, cy, oi, entry_t, exit_t)
        assignments[bid] = {
            "block_id":   bid,
            "bay_id":     bay_id,
            "x":          cx,
            "y":          cy,
            "orient_idx": oi,
            "entry_time": entry_t,
            "exit_time":  exit_t,
        }
        n_candidates_accepted += 1
        t_commit += (time.time() - t0)

    return failed

alns_optimizer.slack_pack_repair_core = hooked_slack_pack_repair_core

# Hook the fallback in alns_slack_pack_repair itself!
orig_alns_slack_pack_repair = alns_optimizer.alns_slack_pack_repair

def hooked_alns_slack_pack_repair(new_seq, ripped_ids, cacher, state, rnd_state, assigns):
    global n_destroyed_blocks_processed, n_candidates_accepted, t_commit
    
    if state.n_blocks > alns_optimizer.SLACK_OPS_MAX_N_BLOCKS:
        return state.repair_greedy_insertion(new_seq, ripped_ids, cacher)

    bays   = state.bays
    blocks = state.blocks
    
    from geometry_oracle import GeometryOracle
    oracles = [GeometryOracle(b["width"], b["height"], cacher) for b in bays]
    assignments = {}
    
    assigns_by_bid = {a["block_id"]: a for a in assigns}

    for entry in new_seq:
        if len(entry) == 3:
            bid, bay_id, oi = entry
            if bid in assigns_by_bid:
                a = assigns_by_bid[bid]
                x, y, entry_t = a["x"], a["y"], a["entry_time"]
            else:
                bid, bay_id, oi, x, y, entry_t = alns_optimizer._unpack_seq_entry(entry, state, cacher)
        else:
            bid, bay_id, oi, x, y, entry_t = entry
            
        exit_t = entry_t + blocks[bid]["processing_time"]
        oracles[bay_id].add_block(bid, x, y, oi, entry_t, exit_t)
        assignments[bid] = {
            "block_id": bid, "bay_id": bay_id, "x": x, "y": y,
            "orient_idx": oi, "entry_time": entry_t, "exit_time": exit_t,
        }

    from hybrid_engine import _candidate_positions
    failed = alns_optimizer.slack_pack_repair_core(
        removed_ids=ripped_ids,
        assignments=assignments,
        blocks=blocks,
        bays=bays,
        oracles=oracles,
        candidate_positions_fn=_candidate_positions,
        shape_cacher=cacher,
        rnd_state=rnd_state,
        **alns_optimizer.SLACK_PACK_REPAIR_KW,
    )

    for bid in failed:
        n_destroyed_blocks_processed += 1
        placement = alns_optimizer._find_delayed_placement(
            bid, blocks[bid], bays, oracles,
            _candidate_positions, cacher,
            earliest_entry=float(blocks[bid].get("release_time", 0.0)),
        )
        if placement is None:
            return None
        
        t0 = time.time()
        bay_id, cx, cy, oi, entry_t, exit_t = placement
        oracles[bay_id].add_block(bid, cx, cy, oi, entry_t, exit_t)
        assignments[bid] = {
            "block_id": bid, "bay_id": bay_id,
            "x": cx, "y": cy,
            "orient_idx": oi,
            "entry_time": entry_t,
            "exit_time":  exit_t,
        }
        n_candidates_accepted += 1
        t_commit += (time.time() - t0)

    ordered = sorted(assignments.values(), key=lambda a: (a["entry_time"], a["block_id"]))
    return [
        (a["block_id"], a["bay_id"], a["orient_idx"],
         a["x"], a["y"], a["entry_time"])
        for a in ordered
    ]

alns_optimizer.alns_slack_pack_repair = hooked_alns_slack_pack_repair

if __name__ == '__main__':
    with open('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json') as f:
        prob = json.load(f)
    
    print("Running probe for 60s...")
    myalgorithm.algorithm(prob, timelimit=60.0)
    
    print(f"\n--- Q2a: Raw Timers & Counters ---")
    print(f"n_destroyed_blocks_processed: {n_destroyed_blocks_processed}")
    print(f"n_candidates_evaluated: {n_candidates_evaluated}")
    print(f"n_candidates_accepted: {n_candidates_accepted}")
    print(f"t_candidate_gen: {t_candidate_gen:.3f}s")
    print(f"t_feasibility_check: {t_feasibility_check:.3f}s")
    print(f"t_slack_scoring: {t_slack_scoring:.3f}s")
    print(f"t_commit: {t_commit:.3f}s")
    
    if n_destroyed_blocks_processed > 0:
        print(f"\n--- Q2b: Derived Metrics ---")
        print(f"Average candidates per destroyed block: {n_candidates_evaluated / n_destroyed_blocks_processed:.1f}")
    if n_candidates_evaluated > 0:
        print(f"Acceptance rate: {n_candidates_accepted / n_candidates_evaluated:.6f}")
        time_per_cand = (t_feasibility_check + t_candidate_gen + t_slack_scoring) / n_candidates_evaluated
        print(f"Time per candidate: {time_per_cand:.6f}s")
