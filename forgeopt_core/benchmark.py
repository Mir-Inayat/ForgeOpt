"""Reproducible 3-policy reactive replanning benchmark on real OGC 2026 instances.

Usage:
    python3 -m forgeopt_core.benchmark
"""

from __future__ import annotations

import datetime as dt
import json
import os
import statistics
from typing import Any, Dict, List

from .repair_policies import run_policy
from .schedule_utils import check_solution, operations_to_assignments

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _default_scenarios() -> List[Dict[str, Any]]:
    return [
        {
            "id": "prob1_temporal_shift",
            "instance": "prob_1",
            "label": "prob_1 — Upstream Delay (+6d on blocks 0–4)",
            "event": {
                "event_type": "TEMPORAL_SHIFT",
                "block_ids": [0, 1, 2, 3, 4],
                "delay_days": 6,
            },
        },
        {
            "id": "prob1_spatial_throttling",
            "instance": "prob_1",
            "label": "prob_1 — Bay 0 Zone Restriction (t=0..18)",
            "event": {
                "event_type": "SPATIAL_THROTTLING",
                "bay_id": 0,
                "start_time": 0,
                "end_time": 18,
                "x1": 0,
                "y1": 0,
                "x2": 26,
                "y2": 20,
            },
        },
        {
            "id": "prob2_temporal_shift",
            "instance": "prob_2",
            "label": "prob_2 — Upstream Delay (+5d on blocks 0–3)",
            "event": {
                "event_type": "TEMPORAL_SHIFT",
                "block_ids": [0, 1, 2, 3],
                "delay_days": 5,
            },
        },
    ]


def run_benchmark(
    output_path: str | None = None,
    alns_iterations: int = 25,
    cold_timelimit: float = 10.0,
) -> Dict[str, Any]:
    scenarios = _default_scenarios()
    policies = ["naive_local_shift", "warm_start_alns", "cold_restart"]
    runs: List[Dict[str, Any]] = []

    for sc in scenarios:
        inst = sc["instance"]
        prob = json.load(open(os.path.join(_ROOT, "train", f"{inst}.json")))
        sol = json.load(open(os.path.join(_ROOT, "solutions", f"{inst}_sol.json")))
        baseline = operations_to_assignments(sol)
        base_check = check_solution(prob, baseline)

        sc_results: Dict[str, Any] = {
            "id": sc["id"],
            "instance": inst,
            "label": sc["label"],
            "event": sc["event"],
            "n_blocks": len(prob["blocks"]),
            "n_bays": len(prob["bays"]),
            "baseline_objective": base_check.get("objective"),
            "baseline_obj1": base_check.get("obj1"),
            "policies": {},
        }

        for pol in policies:
            print(f"[benchmark] {sc['id']} :: {pol} ...", flush=True)
            res = run_policy(
                pol,
                prob,
                baseline,
                sc["event"],
                alns_iterations=alns_iterations,
                cold_timelimit=cold_timelimit,
            )
            sc_results["policies"][pol] = {
                "latency_ms": res["latency_ms"],
                "latency_s": res["latency_s"],
                "feasible": res["feasible"],
                "stage": res["stage"],
                "objective": res["objective"],
                "obj1": res["obj1"],
                "obj2": res["obj2"],
                "obj3": res["obj3"],
                "spatial_churn_pct": res["churn"]["spatial_churn_pct"],
                "schedule_churn_pct": res["churn"]["schedule_churn_pct"],
                "moved_spatial_blocks": res["churn"]["moved_spatial_blocks"],
                "moved_any_blocks": res["churn"]["moved_any_blocks"],
                "avg_time_shift": res["churn"]["avg_time_shift"],
                "blast_radius_size": len(res["blast_radius"]["affected_ids"]),
                "frozen_size": len(res["blast_radius"]["frozen_ids"]),
                "convergence": res["convergence"],
            }
            print(
                f"  -> feas={res['feasible']} obj={res['objective']} obj1={res['obj1']} "
                f"latency={res['latency_s']}s spatial_churn={res['churn']['spatial_churn_pct']}%",
                flush=True,
            )
        runs.append(sc_results)

    summary: Dict[str, Any] = {}
    for pol in policies:
        p_rows = [r["policies"][pol] for r in runs]
        summary[pol] = {
            "avg_latency_s": round(statistics.mean(x["latency_s"] for x in p_rows), 3),
            "avg_spatial_churn_pct": round(statistics.mean(x["spatial_churn_pct"] for x in p_rows), 2),
            "avg_schedule_churn_pct": round(statistics.mean(x["schedule_churn_pct"] for x in p_rows), 2),
            "avg_objective": round(statistics.mean(x["objective"] for x in p_rows if x["objective"] is not None), 1),
            "avg_obj1_tardiness": round(statistics.mean(x["obj1"] for x in p_rows if x["obj1"] is not None), 2),
            "feasibility_pass_rate": round(100.0 * sum(1 for x in p_rows if x["feasible"]) / len(p_rows), 1),
            "runs_passed": sum(1 for x in p_rows if x["feasible"]),
            "runs_total": len(p_rows),
        }

    payload = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "config": {
            "alns_iterations": alns_iterations,
            "cold_restart_timelimit_s": cold_timelimit,
            "seed": 42,
        },
        "summary": summary,
        "scenarios": runs,
    }

    if output_path is None:
        output_path = os.path.join(_ROOT, "benchmarks", "reactive_benchmark_results.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"[benchmark] Saved real results to {output_path}", flush=True)
    return payload


if __name__ == "__main__":
    run_benchmark()
