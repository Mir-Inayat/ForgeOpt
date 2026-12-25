"""Conversion, metrics, and disruption-application helpers for OGC 2026 schedules."""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional, Tuple

from . import _BASELINE_DIR  # noqa: F401
import utils


def operations_to_assignments(solution: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Convert an OGC solution dict (operations keyed by time step) into a flat list of block assignments."""
    entries: Dict[int, Dict[str, Any]] = {}
    exits: Dict[int, int] = {}

    ops_map = solution.get("operations", {})
    for t_str, ops in ops_map.items():
        t = int(t_str)
        for op in ops:
            bid = int(op["block_id"])
            if op["type"] == "ENTRY":
                entries[bid] = {
                    "block_id": bid,
                    "bay_id": int(op["bay_id"]),
                    "x": int(op["x"]),
                    "y": int(op["y"]),
                    "orient_idx": int(op["orient_idx"]),
                    "entry_time": t,
                }
            elif op["type"] == "EXIT":
                exits[bid] = t

    assignments: List[Dict[str, Any]] = []
    for bid in sorted(entries):
        rec = dict(entries[bid])
        rec["exit_time"] = exits[bid]
        assignments.append(rec)
    return assignments


def assignments_to_operations(assignments: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Convert flat block assignments back into an OGC-compliant operations dict (EXIT before ENTRY at same t)."""
    buckets: Dict[int, List[Tuple[int, int, Dict[str, Any]]]] = {}
    for a in assignments:
        bid = int(a["block_id"])
        bay = int(a["bay_id"])
        t_entry = int(a["entry_time"])
        t_exit = int(a["exit_time"])
        buckets.setdefault(t_exit, []).append(
            (0, bid, {"type": "EXIT", "block_id": bid, "bay_id": bay})
        )
        buckets.setdefault(t_entry, []).append(
            (
                1,
                bid,
                {
                    "type": "ENTRY",
                    "block_id": bid,
                    "bay_id": bay,
                    "x": int(a["x"]),
                    "y": int(a["y"]),
                    "orient_idx": int(a["orient_idx"]),
                },
            )
        )

    operations: Dict[str, List[Dict[str, Any]]] = {}
    for t in sorted(buckets):
        items = sorted(buckets[t], key=lambda item: (item[0], item[1]))
        operations[str(t)] = [item[2] for item in items]
    return {"operations": operations}


def compute_churn(
    baseline: List[Dict[str, Any]],
    repaired: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Compute exact plan stability / churn metrics comparing repaired against baseline assignments."""
    base_map = {int(a["block_id"]): a for a in baseline}
    rep_map = {int(a["block_id"]): a for a in repaired}
    common_ids = sorted(set(base_map) & set(rep_map))

    if not common_ids:
        return {
            "total_blocks": 0,
            "moved_spatial_blocks": 0,
            "moved_any_blocks": 0,
            "spatial_churn_pct": 0.0,
            "schedule_churn_pct": 0.0,
            "avg_time_shift": 0.0,
        }

    spatial_moved = 0
    any_moved = 0
    total_time_shift = 0

    for bid in common_ids:
        b = base_map[bid]
        r = rep_map[bid]
        spatial_changed = (
            b["bay_id"] != r["bay_id"]
            or b["x"] != r["x"]
            or b["y"] != r["y"]
            or b["orient_idx"] != r["orient_idx"]
        )
        time_diff = abs(int(r["entry_time"]) - int(b["entry_time"]))
        if spatial_changed:
            spatial_moved += 1
        if spatial_changed or time_diff > 0:
            any_moved += 1
        total_time_shift += time_diff

    n = len(common_ids)
    return {
        "total_blocks": n,
        "moved_spatial_blocks": spatial_moved,
        "moved_any_blocks": any_moved,
        "spatial_churn_pct": round(100.0 * spatial_moved / n, 2),
        "schedule_churn_pct": round(100.0 * any_moved / n, 2),
        "avg_time_shift": round(total_time_shift / n, 2),
    }


def apply_disruption_to_problem(
    prob_info: Dict[str, Any],
    event: Dict[str, Any],
) -> Dict[str, Any]:
    """Return a deep-copied prob_info reflecting any problem-level disruption (e.g. TEMPORAL_SHIFT, DYNAMIC_INJECTION)."""
    prob = copy.deepcopy(prob_info)
    etype = event.get("event_type")

    if etype == "TEMPORAL_SHIFT":
        delay = int(event.get("delay_days", 0))
        target_ids = event.get("block_ids")
        if target_ids is None and event.get("block_id") is not None:
            target_ids = [int(event["block_id"])]
        for bid in target_ids or []:
            if 0 <= int(bid) < len(prob["blocks"]):
                blk = prob["blocks"][int(bid)]
                blk["release_time"] = max(0, int(blk.get("release_time", 0)) + delay)

    elif etype == "DYNAMIC_INJECTION":
        # Append a real rectangular rush block into prob["blocks"]
        w = int(event.get("width", 6))
        h = int(event.get("height", 6))
        release_t = int(event.get("release_time", 0))
        proc_t = int(event.get("processing_time", 4))
        due_t = int(event.get("due_date", release_t + proc_t + 2))
        n_bays = len(prob["bays"])
        poly = [[0, 0], [w, 0], [w, h], [0, h]]
        poly_r = [[0, 0], [h, 0], [h, w], [0, w]]
        new_block = {
            "release_time": release_t,
            "due_date": due_t,
            "processing_time": proc_t,
            "workload": int(event.get("workload", max(1, (w * h) // 10))),
            "bay_preferences": [0] * n_bays,
            "shape": [
                {"layers": [poly]},
                {"layers": [poly_r]},
            ],
        }
        prob["blocks"].append(new_block)

    return prob


def check_solution(prob_info: Dict[str, Any], assignments: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Validate assignments against the unmodified official utils.check_feasibility."""
    sol = assignments_to_operations(assignments)
    res = utils.check_feasibility(prob_info, sol)
    return res


def get_block_polygons_world(
    prob_info: Dict[str, Any],
    assignment: Dict[str, Any],
    cacher: Any,
) -> List[Optional[List[List[float]]]]:
    """Return world-space polygon vertex coordinates per layer for UI rendering."""
    shape = cacher.get_shape(int(assignment["block_id"]), int(assignment["orient_idx"]))
    x = float(assignment["x"])
    y = float(assignment["y"])
    layers_out: List[Optional[List[List[float]]]] = []
    for p in shape["polygons"]:
        if p is None:
            layers_out.append(None)
        else:
            coords = [[round(cx + x, 2), round(cy + y, 2)] for cx, cy in p.exterior.coords]
            layers_out.append(coords)
    return layers_out


def time_overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    """Return True if half-open intervals [a_start, a_end) and [b_start, b_end) overlap."""
    return max(a_start, b_start) < min(a_end, b_end)
