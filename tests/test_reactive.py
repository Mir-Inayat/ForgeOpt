"""Real end-to-end tests for the reactive replanning engine against utils.check_feasibility."""

import json
import os

import pytest

from forgeopt_core.blast_radius import BlastRadiusCalculator
from forgeopt_core.repair_policies import (
    repair_naive_local_shift,
    repair_warm_start_alns,
)
from forgeopt_core.schedule_utils import operations_to_assignments
from geometry_oracle import ShapeCacher

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture
def prob1_and_baseline():
    prob = json.load(open(os.path.join(ROOT, "train", "prob_1.json")))
    sol = json.load(open(os.path.join(ROOT, "solutions", "prob_1_sol.json")))
    return prob, operations_to_assignments(sol)


def test_blast_radius_isolates_subset(prob1_and_baseline):
    prob, baseline = prob1_and_baseline
    cacher = ShapeCacher(prob["blocks"])
    calc = BlastRadiusCalculator(prob, baseline, cacher)
    res = calc.compute({"event_type": "TEMPORAL_SHIFT", "block_ids": [0, 1], "delay_days": 5})
    assert 0 in res["seed_ids"] and 1 in res["seed_ids"]
    assert set(res["affected_ids"]).isdisjoint(set(res["frozen_ids"]))
    assert len(res["affected_ids"]) + len(res["frozen_ids"]) == len(baseline)
    assert len(res["frozen_ids"]) > 0


def test_naive_local_shift_feasible_and_zero_spatial_churn(prob1_and_baseline):
    prob, baseline = prob1_and_baseline
    event = {"event_type": "TEMPORAL_SHIFT", "block_ids": [0, 1, 2], "delay_days": 5}
    res = repair_naive_local_shift(prob, baseline, event)
    assert res["feasible"] is True
    assert res["stage"] == 5
    assert res["churn"]["spatial_churn_pct"] == 0.0


def test_warm_start_alns_feasible_and_preserves_frozen_blocks(prob1_and_baseline):
    prob, baseline = prob1_and_baseline
    event = {"event_type": "TEMPORAL_SHIFT", "block_ids": [0, 1, 2, 3], "delay_days": 6}
    res = repair_warm_start_alns(prob, baseline, event, iterations=10, seed=42)
    assert res["feasible"] is True
    assert res["stage"] == 5

    frozen = set(res["blast_radius"]["frozen_ids"])
    base_map = {a["block_id"]: a for a in baseline}
    rep_map = {a["block_id"]: a for a in res["assignments"]}
    for bid in frozen:
        assert rep_map[bid] == base_map[bid], f"Frozen block {bid} was mutated!"


def test_spatial_throttling_and_dynamic_injection(prob1_and_baseline):
    prob, baseline = prob1_and_baseline

    zone_event = {
        "event_type": "SPATIAL_THROTTLING",
        "bay_id": 0,
        "start_time": 0,
        "end_time": 12,
        "x1": 0,
        "y1": 0,
        "x2": 20,
        "y2": 20,
    }
    z_res = repair_warm_start_alns(prob, baseline, zone_event, iterations=8, seed=42)
    assert z_res["feasible"] is True
    assert z_res["stage"] == 5

    rush_event = {
        "event_type": "DYNAMIC_INJECTION",
        "bay_id": 0,
        "width": 5,
        "height": 5,
        "release_time": 2,
        "processing_time": 4,
        "due_date": 10,
    }
    r_res = repair_warm_start_alns(prob, baseline, rush_event, iterations=8, seed=42)
    assert r_res["feasible"] is True
    assert r_res["stage"] == 5
    assert len(r_res["assignments"]) == len(baseline) + 1
