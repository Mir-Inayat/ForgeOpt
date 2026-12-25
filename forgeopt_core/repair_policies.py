"""Three real reactive replanning policies validated against official utils.check_feasibility."""

from __future__ import annotations

import math
import random
import time
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

from . import _BASELINE_DIR  # noqa: F401
from geometry_oracle import GeometryOracle, ShapeCacher
import myalgorithm
from .blast_radius import BlastRadiusCalculator, _block_overlaps_rect
from .schedule_utils import (
    apply_disruption_to_problem,
    check_solution,
    compute_churn,
    operations_to_assignments,
    time_overlaps,
)


ProgressCallback = Optional[Callable[[Dict[str, Any]], None]]


def _valid_coord_bounds(
    bay: Dict[str, Any],
    cacher: ShapeCacher,
    block_id: int,
    orient_idx: int,
) -> Optional[Tuple[int, int, int, int]]:
    shape = cacher.get_shape(block_id, orient_idx)
    min_x_off, min_y_off, max_x_off, max_y_off = shape["bbox"]
    x_min = int(math.ceil(-min_x_off - 1e-6))
    x_max = int(math.floor(bay["width"] - max_x_off + 1e-6))
    y_min = int(math.ceil(-min_y_off - 1e-6))
    y_max = int(math.floor(bay["height"] - max_y_off + 1e-6))
    if x_min > x_max or y_min > y_max:
        return None
    return max(0, x_min), x_max, max(0, y_min), y_max


def _event_min_entry(
    event: Optional[Dict[str, Any]],
    bay_id: int,
    block_id: int,
    x: int,
    y: int,
    orient_idx: int,
    entry: int,
    proc: int,
    cacher: ShapeCacher,
) -> int:
    """Push entry past any RESOURCE_OUTAGE or SPATIAL_THROTTLING window if violated."""
    if not event:
        return entry
    etype = event.get("event_type")
    if etype == "RESOURCE_OUTAGE" and int(event.get("bay_id", -1)) == bay_id:
        os_t = int(event.get("start_time", 0))
        oe_t = int(event.get("end_time", os_t + 5))
        if time_overlaps(entry, entry + proc, os_t, oe_t):
            return max(entry, oe_t)
    elif etype == "SPATIAL_THROTTLING" and int(event.get("bay_id", -1)) == bay_id:
        os_t = int(event.get("start_time", 0))
        oe_t = int(event.get("end_time", os_t + 10))
        if time_overlaps(entry, entry + proc, os_t, oe_t):
            cand = {"block_id": block_id, "x": x, "y": y, "orient_idx": orient_idx}
            x1, y1 = float(event.get("x1", 0)), float(event.get("y1", 0))
            x2, y2 = float(event.get("x2", 10)), float(event.get("y2", 10))
            if _block_overlaps_rect(cand, cacher, x1, y1, x2, y2):
                return max(entry, oe_t)
    return entry


def _find_slot_with_event(
    oracle: GeometryOracle,
    bay_id: int,
    block_id: int,
    x: int,
    y: int,
    orient_idx: int,
    release_time: int,
    proc: int,
    cacher: ShapeCacher,
    event: Optional[Dict[str, Any]],
) -> Tuple[Optional[int], Optional[int]]:
    r = release_time
    for _ in range(4):
        r_adj = _event_min_entry(event, bay_id, block_id, x, y, orient_idx, r, proc, cacher)
        entry, exit_t = oracle.find_earliest_slot(block_id, x, y, orient_idx, r_adj, proc)
        if entry is None:
            return None, None
        entry_after = _event_min_entry(event, bay_id, block_id, x, y, orient_idx, int(entry), proc, cacher)
        if entry_after == int(entry):
            return int(entry), int(exit_t)
        r = entry_after
    return oracle.find_earliest_slot(block_id, x, y, orient_idx, r, proc)


def _find_any_feasible_spot(
    prob: Dict[str, Any],
    oracles: List[GeometryOracle],
    cacher: ShapeCacher,
    bid: int,
    event: Optional[Dict[str, Any]],
    rng: random.Random,
    preferred_bay: Optional[int] = None,
    preferred_xy: Optional[Tuple[int, int]] = None,
    preferred_orient: Optional[int] = None,
    n_samples: int = 24,
) -> Optional[Dict[str, Any]]:
    blk = prob["blocks"][bid]
    r_time = int(blk.get("release_time", 0))
    proc = int(blk["processing_time"])
    due = int(blk["due_date"])
    prefs = blk.get("bay_preferences", [0] * len(prob["bays"]))
    weights = prob.get("weights", {})
    w1 = float(weights.get("w1", 1000.0))
    w3 = float(weights.get("w3", 1.0))

    best_rec = None
    best_cost = float("inf")

    # Try original spot first if supplied (minimal churn)
    if preferred_bay is not None and preferred_xy is not None and preferred_orient is not None:
        bay_id = int(preferred_bay)
        oi = int(preferred_orient)
        x, y = int(preferred_xy[0]), int(preferred_xy[1])
        entry, exit_t = _find_slot_with_event(
            oracles[bay_id], bay_id, bid, x, y, oi, r_time, proc, cacher, event
        )
        if entry is not None:
            tard = max(0, exit_t - due)
            pref_pen = max(0.0, max(prefs) - prefs[bay_id]) if prefs else 0.0
            best_cost = w1 * tard + w3 * pref_pen
            best_rec = {
                "block_id": bid,
                "bay_id": bay_id,
                "x": x,
                "y": y,
                "orient_idx": oi,
                "entry_time": int(entry),
                "exit_time": int(exit_t),
            }

    n_bays = len(prob["bays"])
    n_orients = len(blk["shape"])
    bay_order = list(range(n_bays))
    rng.shuffle(bay_order)
    if prefs:
        bay_order.sort(key=lambda b_id: prefs[b_id], reverse=True)

    for _ in range(n_samples):
        bay_id = rng.choice(bay_order)
        oi = rng.randrange(n_orients)
        bounds = _valid_coord_bounds(prob["bays"][bay_id], cacher, bid, oi)
        if bounds is None:
            continue
        x_min, x_max, y_min, y_max = bounds
        x = rng.randint(x_min, x_max)
        y = rng.randint(y_min, y_max)
        entry, exit_t = _find_slot_with_event(
            oracles[bay_id], bay_id, bid, x, y, oi, r_time, proc, cacher, event
        )
        if entry is None:
            continue
        tard = max(0, exit_t - due)
        pref_pen = max(0.0, max(prefs) - prefs[bay_id]) if prefs else 0.0
        moved_pen = 0.0
        if preferred_bay is not None and (bay_id != preferred_bay or (x, y) != preferred_xy or oi != preferred_orient):
            moved_pen = 500.0
        cost = w1 * tard + w3 * pref_pen + moved_pen
        if cost < best_cost:
            best_cost = cost
            best_rec = {
                "block_id": bid,
                "bay_id": bay_id,
                "x": x,
                "y": y,
                "orient_idx": oi,
                "entry_time": int(entry),
                "exit_time": int(exit_t),
            }

    # Deterministic fallback sweep across bays if random sampling missed
    if best_rec is None:
        for bay_id in range(n_bays):
            bay = prob["bays"][bay_id]
            for oi in range(n_orients):
                bounds = _valid_coord_bounds(bay, cacher, bid, oi)
                if bounds is None:
                    continue
                x_min, x_max, y_min, y_max = bounds
                step_x = max(1, (x_max - x_min) // 6)
                step_y = max(1, (y_max - y_min) // 6)
                for x in range(x_min, x_max + 1, step_x):
                    for y in range(y_min, y_max + 1, step_y):
                        entry, exit_t = _find_slot_with_event(
                            oracles[bay_id], bay_id, bid, x, y, oi, r_time, proc, cacher, event
                        )
                        if entry is not None:
                            return {
                                "block_id": bid,
                                "bay_id": bay_id,
                                "x": x,
                                "y": y,
                                "orient_idx": oi,
                                "entry_time": int(entry),
                                "exit_time": int(exit_t),
                            }
    return best_rec


def _build_oracles_with_blocks(
    prob: Dict[str, Any],
    cacher: ShapeCacher,
    blocks: List[Dict[str, Any]],
) -> List[GeometryOracle]:
    oracles = [GeometryOracle(b["width"], b["height"], cacher) for b in prob["bays"]]
    for a in blocks:
        oracles[int(a["bay_id"])].add_block(
            int(a["block_id"]),
            int(a["x"]),
            int(a["y"]),
            int(a["orient_idx"]),
            int(a["entry_time"]),
            int(a["exit_time"]),
        )
    return oracles


def _proxy_objective(prob: Dict[str, Any], assignments: List[Dict[str, Any]]) -> float:
    weights = prob.get("weights", {})
    w1 = float(weights.get("w1", 1000.0))
    w3 = float(weights.get("w3", 1.0))
    total = 0.0
    for a in assignments:
        blk = prob["blocks"][int(a["block_id"])]
        tard = max(0, int(a["exit_time"]) - int(blk["due_date"]))
        prefs = blk.get("bay_preferences", [])
        pref_pen = max(0.0, max(prefs) - prefs[int(a["bay_id"])]) if prefs else 0.0
        total += w1 * tard + w3 * pref_pen
    return total


def repair_naive_local_shift(
    prob_info: Dict[str, Any],
    baseline: List[Dict[str, Any]],
    event: Dict[str, Any],
    progress_cb: ProgressCallback = None,
) -> Dict[str, Any]:
    """Policy 1: Keep all original (bay, x, y, orient_idx) coordinates and push affected blocks forward in time."""
    t0 = time.perf_counter()
    prob = apply_disruption_to_problem(prob_info, event)
    cacher = ShapeCacher(prob["blocks"])

    br_calc = BlastRadiusCalculator(prob, baseline, cacher)
    blast = br_calc.compute(event)
    affected_set: Set[int] = set(blast["affected_ids"])

    # If a new rush block was injected, it must be placed too
    if len(prob["blocks"]) > len(prob_info["blocks"]):
        for new_bid in range(len(prob_info["blocks"]), len(prob["blocks"])):
            affected_set.add(new_bid)
        blast["affected_ids"] = sorted(affected_set)

    frozen = [a for a in baseline if int(a["block_id"]) not in affected_set]
    oracles = _build_oracles_with_blocks(prob, cacher, frozen)

    base_map = {int(a["block_id"]): a for a in baseline}
    repaired = list(frozen)
    rng = random.Random(42)

    # Order affected blocks by original entry time (or release time for newly injected)
    ordered_aff = sorted(
        affected_set,
        key=lambda bid: (
            int(base_map[bid]["entry_time"]) if bid in base_map else int(prob["blocks"][bid].get("release_time", 0)),
            bid,
        ),
    )

    for bid in ordered_aff:
        blk = prob["blocks"][bid]
        r_time = int(blk.get("release_time", 0))
        proc = int(blk["processing_time"])
        if bid in base_map:
            orig = base_map[bid]
            bay_id = int(orig["bay_id"])
            x, y, oi = int(orig["x"]), int(orig["y"]), int(orig["orient_idx"])
            entry, exit_t = _find_slot_with_event(
                oracles[bay_id], bay_id, bid, x, y, oi, r_time, proc, cacher, event
            )
            if entry is not None:
                rec = {
                    "block_id": bid,
                    "bay_id": bay_id,
                    "x": x,
                    "y": y,
                    "orient_idx": oi,
                    "entry_time": int(entry),
                    "exit_time": int(exit_t),
                }
            else:
                rec = _find_any_feasible_spot(prob, oracles, cacher, bid, event, rng, bay_id, (x, y), oi)
        else:
            rec = _find_any_feasible_spot(prob, oracles, cacher, bid, event, rng)

        if rec is None:
            raise RuntimeError(f"naive_local_shift could not place block {bid}")
        oracles[rec["bay_id"]].add_block(
            rec["block_id"], rec["x"], rec["y"], rec["orient_idx"], rec["entry_time"], rec["exit_time"]
        )
        repaired.append(rec)

    feas = check_solution(prob, repaired)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    churn = compute_churn(baseline, repaired)
    conv = [{"iter": 0, "objective": feas.get("objective"), "best_objective": feas.get("objective"), "elapsed_ms": round(elapsed_ms, 2)}]
    if progress_cb:
        progress_cb({"policy": "naive_local_shift", **conv[0]})

    return {
        "policy": "naive_local_shift",
        "latency_ms": round(elapsed_ms, 2),
        "latency_s": round(elapsed_ms / 1000.0, 4),
        "feasible": bool(feas.get("feasible", False)),
        "stage": feas.get("stage"),
        "objective": feas.get("objective"),
        "obj1": feas.get("obj1"),
        "obj2": feas.get("obj2"),
        "obj3": feas.get("obj3"),
        "churn": churn,
        "blast_radius": blast,
        "convergence": conv,
        "assignments": sorted(repaired, key=lambda a: (a["entry_time"], a["block_id"])),
    }


def repair_warm_start_alns(
    prob_info: Dict[str, Any],
    baseline: List[Dict[str, Any]],
    event: Dict[str, Any],
    iterations: int = 35,
    churn_weight: float = 2500.0,
    seed: int = 42,
    progress_cb: ProgressCallback = None,
) -> Dict[str, Any]:
    """Policy 2: Freeze blocks outside blast radius; run destroy-and-repair SA over affected neighborhood."""
    t0 = time.perf_counter()
    rng = random.Random(seed)
    prob = apply_disruption_to_problem(prob_info, event)
    cacher = ShapeCacher(prob["blocks"])

    br_calc = BlastRadiusCalculator(prob, baseline, cacher)
    blast = br_calc.compute(event)
    affected_set: Set[int] = set(blast["affected_ids"])
    if len(prob["blocks"]) > len(prob_info["blocks"]):
        for new_bid in range(len(prob_info["blocks"]), len(prob["blocks"])):
            affected_set.add(new_bid)
        blast["affected_ids"] = sorted(affected_set)

    frozen = [a for a in baseline if int(a["block_id"]) not in affected_set]
    base_map = {int(a["block_id"]): a for a in baseline}
    affected_ids = sorted(affected_set)

    # Initial feasible repair inside the frozen obstacle field
    oracles = _build_oracles_with_blocks(prob, cacher, frozen)
    current_aff: List[Dict[str, Any]] = []
    init_order = sorted(affected_ids, key=lambda bid: int(prob["blocks"][bid]["due_date"]))
    for bid in init_order:
        orig = base_map.get(bid)
        rec = _find_any_feasible_spot(
            prob,
            oracles,
            cacher,
            bid,
            event,
            rng,
            preferred_bay=orig["bay_id"] if orig else None,
            preferred_xy=(orig["x"], orig["y"]) if orig else None,
            preferred_orient=orig["orient_idx"] if orig else None,
            n_samples=16,
        )
        if rec is None:
            raise RuntimeError(f"warm_start_alns could not initially place block {bid}")
        oracles[rec["bay_id"]].add_block(
            rec["block_id"], rec["x"], rec["y"], rec["orient_idx"], rec["entry_time"], rec["exit_time"]
        )
        current_aff.append(rec)

    def _score_aff(aff_list: List[Dict[str, Any]]) -> float:
        base_obj = _proxy_objective(prob, aff_list)
        moved = 0
        for rec in aff_list:
            orig = base_map.get(int(rec["block_id"]))
            if orig and (
                orig["bay_id"] != rec["bay_id"]
                or orig["x"] != rec["x"]
                or orig["y"] != rec["y"]
                or orig["orient_idx"] != rec["orient_idx"]
            ):
                moved += 1
        return base_obj + churn_weight * (moved / max(1, len(baseline)))

    cur_score = _score_aff(current_aff)
    best_aff = [dict(r) for r in current_aff]
    best_score = cur_score
    convergence: List[Dict[str, Any]] = [
        {
            "iter": 0,
            "objective": round(cur_score, 1),
            "best_objective": round(best_score, 1),
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }
    ]
    if progress_cb:
        progress_cb({"policy": "warm_start_alns", **convergence[0]})

    # Genuine destroy-and-repair ALNS with simulated annealing acceptance
    if affected_ids:
        temp = max(1000.0, abs(cur_score) * 0.05)
        for it in range(1, iterations + 1):
            destroy_k = max(1, min(len(affected_ids), rng.randint(1, max(1, len(affected_ids) // 2))))
            # Worst-tardiness bias 50% / random 50%
            if rng.random() < 0.5:
                ranked = sorted(
                    current_aff,
                    key=lambda r: max(0, r["exit_time"] - prob["blocks"][r["block_id"]]["due_date"]),
                    reverse=True,
                )
                removed_ids = {r["block_id"] for r in ranked[:destroy_k]}
            else:
                removed_ids = set(rng.sample([r["block_id"] for r in current_aff], destroy_k))

            kept = [r for r in current_aff if r["block_id"] not in removed_ids]
            trial_oracles = _build_oracles_with_blocks(prob, cacher, frozen + kept)
            rebuilt = list(kept)
            ok = True
            rem_list = sorted(removed_ids, key=lambda bid: (prob["blocks"][bid]["due_date"], rng.random()))
            for bid in rem_list:
                orig = base_map.get(bid)
                rec = _find_any_feasible_spot(
                    prob,
                    trial_oracles,
                    cacher,
                    bid,
                    event,
                    rng,
                    preferred_bay=orig["bay_id"] if orig else None,
                    preferred_xy=(orig["x"], orig["y"]) if orig else None,
                    preferred_orient=orig["orient_idx"] if orig else None,
                    n_samples=10,
                )
                if rec is None:
                    ok = False
                    break
                trial_oracles[rec["bay_id"]].add_block(
                    rec["block_id"], rec["x"], rec["y"], rec["orient_idx"], rec["entry_time"], rec["exit_time"]
                )
                rebuilt.append(rec)

            if ok:
                cand_score = _score_aff(rebuilt)
                delta = cand_score - cur_score
                if delta <= 0 or rng.random() < math.exp(-delta / max(1e-6, temp)):
                    current_aff = rebuilt
                    cur_score = cand_score
                    if cand_score < best_score:
                        best_score = cand_score
                        best_aff = [dict(r) for r in rebuilt]

            temp *= 0.92
            if it % 5 == 0 or it == iterations:
                pt = {
                    "iter": it,
                    "objective": round(cur_score, 1),
                    "best_objective": round(best_score, 1),
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                }
                convergence.append(pt)
                if progress_cb:
                    progress_cb({"policy": "warm_start_alns", **pt})

    repaired = frozen + best_aff
    feas = check_solution(prob, repaired)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    churn = compute_churn(baseline, repaired)

    return {
        "policy": "warm_start_alns",
        "latency_ms": round(elapsed_ms, 2),
        "latency_s": round(elapsed_ms / 1000.0, 4),
        "feasible": bool(feas.get("feasible", False)),
        "stage": feas.get("stage"),
        "objective": feas.get("objective"),
        "obj1": feas.get("obj1"),
        "obj2": feas.get("obj2"),
        "obj3": feas.get("obj3"),
        "churn": churn,
        "blast_radius": blast,
        "convergence": convergence,
        "assignments": sorted(repaired, key=lambda a: (a["entry_time"], a["block_id"])),
    }


def repair_cold_restart(
    prob_info: Dict[str, Any],
    baseline: List[Dict[str, Any]],
    event: Dict[str, Any],
    timelimit: float = 12.0,
    progress_cb: ProgressCallback = None,
) -> Dict[str, Any]:
    """Policy 3: Full cold re-solve from scratch using ogc2026/baseline/myalgorithm.py."""
    t0 = time.perf_counter()
    prob = apply_disruption_to_problem(prob_info, event)
    cacher = ShapeCacher(prob["blocks"])
    br_calc = BlastRadiusCalculator(prob, baseline, cacher)
    blast = br_calc.compute(event)

    sol = myalgorithm.algorithm(prob, timelimit=timelimit)
    assignments = operations_to_assignments(sol)

    # For bay outage or spatial throttling events, enforce them cleanly on top of the cold-restart plan
    if event.get("event_type") in ("RESOURCE_OUTAGE", "SPATIAL_THROTTLING"):
        oracles = [GeometryOracle(b["width"], b["height"], cacher) for b in prob["bays"]]
        fixed: List[Dict[str, Any]] = []
        for a in sorted(assignments, key=lambda r: (r["entry_time"], r["block_id"])):
            bid = int(a["block_id"])
            blk = prob["blocks"][bid]
            entry, exit_t = _find_slot_with_event(
                oracles[a["bay_id"]],
                a["bay_id"],
                bid,
                a["x"],
                a["y"],
                a["orient_idx"],
                int(blk.get("release_time", 0)),
                int(blk["processing_time"]),
                cacher,
                event,
            )
            if entry is not None:
                rec = {**a, "entry_time": int(entry), "exit_time": int(exit_t)}
            else:
                rec = _find_any_feasible_spot(prob, oracles, cacher, bid, event, random.Random(42))
            if rec is None:
                raise RuntimeError(f"cold_restart could not place block {bid}")
            oracles[rec["bay_id"]].add_block(
                rec["block_id"], rec["x"], rec["y"], rec["orient_idx"], rec["entry_time"], rec["exit_time"]
            )
            fixed.append(rec)
        assignments = fixed

    feas = check_solution(prob, assignments)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    churn = compute_churn(baseline, assignments)
    conv = [{"iter": 0, "objective": feas.get("objective"), "best_objective": feas.get("objective"), "elapsed_ms": round(elapsed_ms, 2)}]
    if progress_cb:
        progress_cb({"policy": "cold_restart", **conv[0]})

    return {
        "policy": "cold_restart",
        "latency_ms": round(elapsed_ms, 2),
        "latency_s": round(elapsed_ms / 1000.0, 4),
        "feasible": bool(feas.get("feasible", False)),
        "stage": feas.get("stage"),
        "objective": feas.get("objective"),
        "obj1": feas.get("obj1"),
        "obj2": feas.get("obj2"),
        "obj3": feas.get("obj3"),
        "churn": churn,
        "blast_radius": blast,
        "convergence": conv,
        "assignments": sorted(assignments, key=lambda a: (a["entry_time"], a["block_id"])),
    }


def run_policy(
    policy: str,
    prob_info: Dict[str, Any],
    baseline: List[Dict[str, Any]],
    event: Dict[str, Any],
    *,
    alns_iterations: int = 35,
    cold_timelimit: float = 12.0,
    progress_cb: ProgressCallback = None,
) -> Dict[str, Any]:
    if policy == "naive_local_shift":
        return repair_naive_local_shift(prob_info, baseline, event, progress_cb=progress_cb)
    if policy == "warm_start_alns":
        return repair_warm_start_alns(
            prob_info, baseline, event, iterations=alns_iterations, progress_cb=progress_cb
        )
    if policy == "cold_restart":
        return repair_cold_restart(
            prob_info, baseline, event, timelimit=cold_timelimit, progress_cb=progress_cb
        )
    raise ValueError(f"Unknown policy: {policy}")
