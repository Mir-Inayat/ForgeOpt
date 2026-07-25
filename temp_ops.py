# =============================================================================
# alns_optimizer.py :: Dynamic Slack-Time Packing Operators (Tier A/B only)
# =============================================================================
import math
from typing import List, Tuple, Dict, Any, Optional

SLACK_SHIFT_DESTROY_KW = dict(
    destroy_rate=0.20,
    early_bias_exp=1.0,
    min_removals=3,
    max_removals=None,
    epsilon=1e-9,
)
SLACK_PACK_REPAIR_KW = dict(
    delay_ratio=0.75,
    fallback_to_earliest=True,
)

SLACK_OPS_MAX_N_BLOCKS = 250

def _slack_shift_score(block, place, epsilon):
    D = float(block["due_date"])
    R = float(block.get("release_time", 0.0))
    P = float(block["processing_time"])
    L = float(block.get("workload", block.get("area", 0.0) * P))

    entry_t = float(place["entry_time"])
    exit_t  = float(place["exit_time"])

    S_residual = D - exit_t
    if S_residual <= 0.0:
        return None

    S_budget = max(D - R - P, epsilon)
    used_lead = max(0.0, entry_t - R)
    early_bias = 1.0 - min(1.0, used_lead / S_budget)
    return S_residual, L, early_bias

def slack_shift_destroy_core(assignments, blocks, destroy_rate, early_bias_exp, min_removals, max_removals, epsilon, rnd_state):
    n_placed = len(assignments)
    if n_placed == 0:
        return []

    k = max(min_removals, int(math.ceil(destroy_rate * n_placed)))
    if max_removals is not None:
        k = min(k, max_removals)
    k = min(k, n_placed)

    scored = []
    for bid, place in assignments.items():
        parts = _slack_shift_score(blocks[bid], place, epsilon)
        if parts is None:
            continue
        S_residual, L, early_bias = parts
        waste = S_residual * L * (early_bias ** early_bias_exp)
        scored.append((waste, bid))

    if not scored:
        return []

    scored.sort(key=lambda p: (-p[0], rnd_state.random()))
    return [bid for _, bid in scored[:k]]

def slack_pack_repair_core(removed_ids, assignments, blocks, bays, oracles, candidate_positions_fn, shape_cacher, delay_ratio, fallback_to_earliest, rnd_state):
    def slack_budget(bid):
        b = blocks[bid]
        return b["due_date"] - b.get("release_time", 0.0) - b["processing_time"]

    order = sorted(removed_ids, key=slack_budget)
    failed = []

    for bid in order:
        b = blocks[bid]
        R = float(b.get("release_time", 0.0))
        P = float(b["processing_time"])
        D = float(b["due_date"])
        S_budget = max(D - R - P, 0.0)

        delta_cap = int(math.floor(delay_ratio * S_budget))
        delta = rnd_state.randint(0, delta_cap) if delta_cap > 0 else 0
        target_entry = R + delta

        placement = _find_delayed_placement(bid, b, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry=target_entry)

        if placement is None and fallback_to_earliest and delta > 0:
            placement = _find_delayed_placement(bid, b, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry=R)

        if placement is None:
            failed.append(bid)
            continue

        bay_id, cx, cy, oi, entry_t, exit_t = placement
        oracles[bay_id].add_block(bid, cx, cy, oi, entry_t, exit_t)
        assignments[bid] = {
            "block_id":   bid,
            "bay_id":     bay_id,
            "x":          int(round(cx)),
            "y":          int(round(cy)),
            "orient_idx": oi,
            "entry_time": int(round(entry_t)),
            "exit_time":  int(round(exit_t)),
        }

    return failed

def _find_delayed_placement(bid, block, bays, oracles, candidate_positions_fn, shape_cacher, earliest_entry):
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

            positions = candidate_positions_fn(bay["width"], bay["height"], oracle.placed_blocks, bbox)
            for cx, cy in positions:
                entry_t, exit_t = oracle.find_earliest_slot(bid, cx, cy, oi, earliest_entry, P)
                if entry_t is None:
                    continue
                key = (-pref, entry_t)
                if best_key is None or key < best_key:
                    best_key, best = key, (bay_id, cx, cy, oi, entry_t, exit_t)
    return best

def alns_slack_shift_destroy(seq, assigns, n, state, rnd_state):
    if state.n_blocks > SLACK_OPS_MAX_N_BLOCKS:
        return seq, []

    kw = dict(SLACK_SHIFT_DESTROY_KW)
    if n is not None and n > 0:
        kw["destroy_rate"] = max(kw["destroy_rate"], n / max(1, len(assigns)))

    # assigns is a list of dicts. We need dict mapping block_id -> dict
    assigns_dict = {a["block_id"]: a for a in assigns}
    ripped = slack_shift_destroy_core(
        assignments=assigns_dict,
        blocks=state.blocks,
        rnd_state=rnd_state,
        **kw,
    )
    ripped_set = set(ripped)
    new_seq = [entry for entry in seq if entry[0] not in ripped_set]
    return new_seq, ripped

def alns_slack_pack_repair(new_seq, ripped_ids, cacher, state, rnd_state):
    if state.n_blocks > SLACK_OPS_MAX_N_BLOCKS:
        return state.repair_greedy_insertion(new_seq, ripped_ids, cacher)

    bays   = state.bays
    blocks = state.blocks
    
    from geometry_oracle import GeometryOracle
    oracles = [GeometryOracle(b["width"], b["height"], cacher) for b in bays]
    assignments = {}

    for entry in new_seq:
        bid, bay_id, oi, x, y, entry_t = _unpack_seq_entry(entry, state, cacher)
        exit_t = entry_t + blocks[bid]["processing_time"]
        oracles[bay_id].add_block(bid, x, y, oi, entry_t, exit_t)
        assignments[bid] = {
            "block_id": bid, "bay_id": bay_id, "x": x, "y": y,
            "orient_idx": oi, "entry_time": entry_t, "exit_time": exit_t,
        }

    from hybrid_engine import _candidate_positions
    failed = slack_pack_repair_core(
        removed_ids=ripped_ids,
        assignments=assignments,
        blocks=blocks,
        bays=bays,
        oracles=oracles,
        candidate_positions_fn=_candidate_positions,
        shape_cacher=cacher,
        rnd_state=rnd_state,
        **SLACK_PACK_REPAIR_KW,
    )

    for bid in failed:
        placement = _find_delayed_placement(
            bid, blocks[bid], bays, oracles,
            _candidate_positions, cacher,
            earliest_entry=float(blocks[bid].get("release_time", 0.0)),
        )
        if placement is None:
            return None
        bay_id, cx, cy, oi, entry_t, exit_t = placement
        oracles[bay_id].add_block(bid, cx, cy, oi, entry_t, exit_t)
        assignments[bid] = {
            "block_id": bid, "bay_id": bay_id,
            "x": int(round(cx)), "y": int(round(cy)),
            "orient_idx": oi,
            "entry_time": int(round(entry_t)),
            "exit_time":  int(round(exit_t)),
        }

    ordered = sorted(assignments.values(), key=lambda a: (a["entry_time"], a["block_id"]))
    return [
        (a["block_id"], a["bay_id"], a["orient_idx"],
         a["x"], a["y"], a["entry_time"])
        for a in ordered
    ]

def _unpack_seq_entry(entry, state, cacher):
    if len(entry) >= 6:
        return entry[0], entry[1], entry[2], entry[3], entry[4], entry[5]
    bid, bay_id, oi = entry[0], entry[1], entry[2]
    # Replay via SequencePacker
    from sequence_packer import SequencePacker
    packer = SequencePacker(state.prob_info, cacher)
    score, assigns = packer.evaluate_sequence([entry])
    a = assigns[0]
    return bid, bay_id, oi, a["x"], a["y"], a["entry_time"]
