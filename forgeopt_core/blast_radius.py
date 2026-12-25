"""Real spatial-temporal transitive-closure blast radius calculator using GeometryOracle."""

from __future__ import annotations

from typing import Any, Dict, List, Set

from shapely.geometry import box as shapely_box
from shapely import affinity

from . import _BASELINE_DIR  # noqa: F401
from geometry_oracle import GeometryOracle, ShapeCacher
from .schedule_utils import time_overlaps


def _block_overlaps_rect(
    assignment: Dict[str, Any],
    cacher: ShapeCacher,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
) -> bool:
    """Check whether any layer polygon of a placed block intersects the axis-aligned rectangle."""
    shape = cacher.get_shape(int(assignment["block_id"]), int(assignment["orient_idx"]))
    ax, ay = float(assignment["x"]), float(assignment["y"])
    # Quick bbox reject
    bx1, by1, bx2, by2 = shape["bbox"]
    if ax + bx2 <= x1 + 1e-6 or ax + bx1 >= x2 - 1e-6:
        return False
    if ay + by2 <= y1 + 1e-6 or ay + by1 >= y2 - 1e-6:
        return False

    zone = shapely_box(x1, y1, x2, y2)
    for p in shape["polygons"]:
        if p is None:
            continue
        wp = affinity.translate(p, xoff=ax, yoff=ay)
        inter = wp.intersection(zone)
        if not inter.is_empty and inter.area > 1e-6:
            return True
    return False


class BlastRadiusCalculator:
    """Computes affected vs. frozen blocks under a disruption using exact polygon layer checks."""

    def __init__(self, prob_info: Dict[str, Any], assignments: List[Dict[str, Any]], cacher: ShapeCacher):
        self.prob_info = prob_info
        self.assignments = assignments
        self.cacher = cacher
        self.by_id: Dict[int, Dict[str, Any]] = {int(a["block_id"]): a for a in assignments}

    def compute(self, event: Dict[str, Any], max_hops: int = 2) -> Dict[str, Any]:
        """Return affected_ids, frozen_ids, seed_ids, and hop-level propagation trace."""
        etype = event.get("event_type")
        seed_ids: Set[int] = set()

        if etype == "TEMPORAL_SHIFT":
            target_ids = event.get("block_ids")
            if target_ids is None and event.get("block_id") is not None:
                target_ids = [int(event["block_id"])]
            for bid in target_ids or []:
                if int(bid) in self.by_id:
                    seed_ids.add(int(bid))

        elif etype == "RESOURCE_OUTAGE":
            bay_id = int(event.get("bay_id", 0))
            t_start = int(event.get("start_time", 0))
            t_end = int(event.get("end_time", t_start + 5))
            for a in self.assignments:
                if int(a["bay_id"]) == bay_id and time_overlaps(
                    int(a["entry_time"]), int(a["exit_time"]), t_start, t_end
                ):
                    seed_ids.add(int(a["block_id"]))

        elif etype == "SPATIAL_THROTTLING":
            bay_id = int(event.get("bay_id", 0))
            t_start = int(event.get("start_time", 0))
            t_end = int(event.get("end_time", t_start + 10))
            x1 = float(event.get("x1", 0))
            y1 = float(event.get("y1", 0))
            x2 = float(event.get("x2", self.prob_info["bays"][bay_id]["width"] * 0.5))
            y2 = float(event.get("y2", self.prob_info["bays"][bay_id]["height"] * 0.5))
            for a in self.assignments:
                if int(a["bay_id"]) == bay_id and time_overlaps(
                    int(a["entry_time"]), int(a["exit_time"]), t_start, t_end
                ):
                    if _block_overlaps_rect(a, self.cacher, x1, y1, x2, y2):
                        seed_ids.add(int(a["block_id"]))

        elif etype == "DYNAMIC_INJECTION":
            bay_id = int(event.get("bay_id", 0))
            t_start = int(event.get("release_time", 0))
            t_end = t_start + int(event.get("processing_time", 4))
            # Seed blocks in the same bay overlapping the rush block's arrival window
            for a in self.assignments:
                if int(a["bay_id"]) == bay_id and time_overlaps(
                    int(a["entry_time"]), int(a["exit_time"]), t_start, t_end
                ):
                    seed_ids.add(int(a["block_id"]))

        # Build per-bay GeometryOracles so propagation checks REAL polygon overlaps
        oracles: Dict[int, GeometryOracle] = {}
        bay_blocks: Dict[int, List[Dict[str, Any]]] = {}
        for a in self.assignments:
            bay_id = int(a["bay_id"])
            bay_blocks.setdefault(bay_id, []).append(a)
        for bay_id, blist in bay_blocks.items():
            bay = self.prob_info["bays"][bay_id]
            oracle = GeometryOracle(bay["width"], bay["height"], self.cacher)
            for a in blist:
                oracle.add_block(
                    int(a["block_id"]),
                    int(a["x"]),
                    int(a["y"]),
                    int(a["orient_idx"]),
                    int(a["entry_time"]),
                    int(a["exit_time"]),
                )
            oracles[bay_id] = oracle

        # Transitive closure propagation across spatially overlapping & temporally close neighbors
        affected: Set[int] = set(seed_ids)
        frontier: Set[int] = set(seed_ids)
        delay_window = max(1, abs(int(event.get("delay_days", 4))))
        if etype == "RESOURCE_OUTAGE":
            delay_window = max(1, int(event.get("end_time", 5)) - int(event.get("start_time", 0)))

        hops_trace: List[List[int]] = [sorted(seed_ids)]
        for _ in range(max_hops):
            if not frontier:
                break
            next_frontier: Set[int] = set()
            for bid in frontier:
                src = self.by_id[bid]
                bay_id = int(src["bay_id"])
                oracle = oracles.get(bay_id)
                if oracle is None:
                    continue
                conflicts = oracle.get_spatial_conflicts(
                    bid, int(src["x"]), int(src["y"]), int(src["orient_idx"])
                )
                if not conflicts:
                    continue
                src_start = int(src["entry_time"])
                src_end = int(src["exit_time"]) + delay_window
                for exist_idx in conflicts:
                    cand = oracle.placed_blocks[exist_idx]
                    cid = int(cand["block_id"])
                    if cid in affected:
                        continue
                    if time_overlaps(src_start, src_end, int(cand["entry_time"]), int(cand["exit_time"])):
                        next_frontier.add(cid)
            affected.update(next_frontier)
            if next_frontier:
                hops_trace.append(sorted(next_frontier))
            frontier = next_frontier

        frozen = sorted(set(self.by_id) - affected)
        return {
            "event_type": etype,
            "seed_ids": sorted(seed_ids),
            "affected_ids": sorted(affected),
            "frozen_ids": frozen,
            "hops": hops_trace,
        }
