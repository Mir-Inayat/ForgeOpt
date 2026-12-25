"""Real FastAPI REST + WebSocket server for ForgeOpt, wired directly to ogc2026/baseline & forgeopt_core."""

from __future__ import annotations

import asyncio
import glob
import json
import os
import uuid
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from forgeopt_core import _BASELINE_DIR  # noqa: F401
from geometry_oracle import ShapeCacher
import myalgorithm
from forgeopt_core.blast_radius import BlastRadiusCalculator
from forgeopt_core.repair_policies import run_policy
from forgeopt_core.schedule_utils import (
    apply_disruption_to_problem,
    check_solution,
    get_block_polygons_world,
    operations_to_assignments,
)

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_UI_DIST = os.path.join(_ROOT, "forgeopt_ui", "dist")
_BENCHMARK_PATH = os.path.join(_ROOT, "benchmarks", "reactive_benchmark_results.json")

app = FastAPI(
    title="ForgeOpt API",
    version="2.0.0",
    description=(
        "Spatial-temporal shipyard block scheduling & reactive replanning API backed by "
        "the OGC 2026 optimization solver and official feasibility validator."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# In-memory store pre-seeded with REAL repository instances & solutions
# ---------------------------------------------------------------------------
INSTANCES: Dict[str, Dict[str, Any]] = {}
PLANS: Dict[str, Dict[str, Any]] = {}
SUBSCRIBERS: Dict[str, List[WebSocket]] = {}


def _load_repo_instances() -> None:
    for folder in ("train", "train2"):
        for path in sorted(glob.glob(os.path.join(_ROOT, folder, "prob_*.json"))):
            name = os.path.basename(path).replace(".json", "")
            sol_path = os.path.join(_ROOT, "solutions", f"{name}_sol.json")
            try:
                with open(path) as f:
                    data = json.load(f)
                INSTANCES[name] = {
                    "id": name,
                    "source": folder,
                    "has_saved_solution": os.path.exists(sol_path),
                    "n_bays": len(data["bays"]),
                    "n_blocks": len(data["blocks"]),
                    "weights": data.get("weights", {}),
                    "bays": data["bays"],
                    "data": data,
                }
            except Exception:
                continue


def _serialize_plan(plan_id: str, prob: Dict[str, Any], assignments: List[Dict[str, Any]], meta: Dict[str, Any]) -> Dict[str, Any]:
    cacher = ShapeCacher(prob["blocks"])
    feas = check_solution(prob, assignments)
    enriched_blocks = []
    max_t = 0
    for a in assignments:
        bid = int(a["block_id"])
        blk = prob["blocks"][bid]
        max_t = max(max_t, int(a["exit_time"]))
        enriched_blocks.append(
            {
                **a,
                "release_time": int(blk.get("release_time", 0)),
                "due_date": int(blk["due_date"]),
                "processing_time": int(blk["processing_time"]),
                "tardiness": max(0, int(a["exit_time"]) - int(blk["due_date"])),
                "polygons": get_block_polygons_world(prob, a, cacher),
            }
        )
    return {
        "plan_id": plan_id,
        "instance_id": meta.get("instance_id"),
        "policy": meta.get("policy", "saved_solution"),
        "parent_plan_id": meta.get("parent_plan_id"),
        "bays": prob["bays"],
        "weights": prob.get("weights", {}),
        "horizon": max_t,
        "feasible": bool(feas.get("feasible", False)),
        "stage": feas.get("stage"),
        "violations": feas.get("violations", [])[:5],
        "objective": feas.get("objective"),
        "obj1": feas.get("obj1"),
        "obj2": feas.get("obj2"),
        "obj3": feas.get("obj3"),
        "latency_ms": meta.get("latency_ms", 0.0),
        "churn": meta.get("churn"),
        "blast_radius": meta.get("blast_radius"),
        "event": meta.get("event"),
        "convergence": meta.get("convergence", []),
        "blocks": enriched_blocks,
        "_prob": prob,
        "_assignments": assignments,
    }


def _public_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in plan.items() if not k.startswith("_")}


async def _broadcast(plan_id: str, message: Dict[str, Any]) -> None:
    conns = list(SUBSCRIBERS.get(plan_id, []))
    dead = []
    for ws in conns:
        try:
            await ws.send_json(message)
        except Exception:
            dead.append(ws)
    for ws in dead:
        if ws in SUBSCRIBERS.get(plan_id, []):
            SUBSCRIBERS[plan_id].remove(ws)


_load_repo_instances()


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------
class SolveRequest(BaseModel):
    instance_id: str = "prob_1"
    use_saved_solution: bool = True
    time_limit_s: float = Field(default=10.0, ge=2.0, le=60.0)


class DisruptionRequest(BaseModel):
    event_type: str = Field(..., pattern="^(TEMPORAL_SHIFT|RESOURCE_OUTAGE|SPATIAL_THROTTLING|DYNAMIC_INJECTION)$")
    policy: str = Field(default="warm_start_alns", pattern="^(naive_local_shift|warm_start_alns|cold_restart)$")
    # TEMPORAL_SHIFT
    block_ids: Optional[List[int]] = None
    delay_days: Optional[int] = 6
    # RESOURCE_OUTAGE / SPATIAL_THROTTLING
    bay_id: Optional[int] = 0
    start_time: Optional[int] = 0
    end_time: Optional[int] = 15
    x1: Optional[float] = 0.0
    y1: Optional[float] = 0.0
    x2: Optional[float] = 25.0
    y2: Optional[float] = 18.0
    # DYNAMIC_INJECTION
    width: Optional[int] = 6
    height: Optional[int] = 6
    release_time: Optional[int] = 2
    processing_time: Optional[int] = 5
    due_date: Optional[int] = 12
    # Solver knobs
    alns_iterations: int = Field(default=30, ge=5, le=100)
    cold_timelimit_s: float = Field(default=8.0, ge=2.0, le=30.0)


class CompareRequest(BaseModel):
    event_type: str = Field(..., pattern="^(TEMPORAL_SHIFT|RESOURCE_OUTAGE|SPATIAL_THROTTLING|DYNAMIC_INJECTION)$")
    block_ids: Optional[List[int]] = None
    delay_days: Optional[int] = 6
    bay_id: Optional[int] = 0
    start_time: Optional[int] = 0
    end_time: Optional[int] = 15
    x1: Optional[float] = 0.0
    y1: Optional[float] = 0.0
    x2: Optional[float] = 25.0
    y2: Optional[float] = 18.0
    width: Optional[int] = 6
    height: Optional[int] = 6
    release_time: Optional[int] = 2
    processing_time: Optional[int] = 5
    due_date: Optional[int] = 12
    alns_iterations: int = Field(default=25, ge=5, le=80)
    cold_timelimit_s: float = Field(default=6.0, ge=2.0, le=20.0)


# ---------------------------------------------------------------------------
# API Routes
# ---------------------------------------------------------------------------
@app.get("/api/v1/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "instances_loaded": len(INSTANCES),
        "saved_solutions_available": sum(1 for i in INSTANCES.values() if i["has_saved_solution"]),
        "benchmarks_available": os.path.exists(_BENCHMARK_PATH),
    }


@app.get("/api/v1/instances")
def list_instances() -> Dict[str, Any]:
    items = [
        {
            "id": v["id"],
            "source": v["source"],
            "n_bays": v["n_bays"],
            "n_blocks": v["n_blocks"],
            "has_saved_solution": v["has_saved_solution"],
        }
        for v in INSTANCES.values()
        if v["has_saved_solution"]
    ]
    items.sort(key=lambda x: (x["n_blocks"], x["id"]))
    return {"instances": items}


@app.post("/api/v1/plans")
async def create_plan(req: SolveRequest) -> Dict[str, Any]:
    inst = INSTANCES.get(req.instance_id)
    if inst is None:
        raise HTTPException(status_code=404, detail=f"Instance '{req.instance_id}' not found")

    prob = inst["data"]
    plan_id = str(uuid.uuid4())[:8]
    sol_path = os.path.join(_ROOT, "solutions", f"{req.instance_id}_sol.json")

    if req.use_saved_solution and os.path.exists(sol_path):
        with open(sol_path) as f:
            sol = json.load(f)
        assignments = operations_to_assignments(sol)
        latency_ms = 0.0
        policy = "saved_ogc_solution"
    else:
        import time

        t0 = time.perf_counter()
        sol = await asyncio.to_thread(myalgorithm.algorithm, prob, req.time_limit_s)
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        assignments = operations_to_assignments(sol)
        policy = "ogc_batch_solver"

    plan = _serialize_plan(
        plan_id,
        prob,
        assignments,
        {"instance_id": req.instance_id, "policy": policy, "latency_ms": latency_ms},
    )
    PLANS[plan_id] = plan
    return _public_plan(plan)


@app.get("/api/v1/plans/{plan_id}")
def get_plan(plan_id: str) -> Dict[str, Any]:
    plan = PLANS.get(plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="Plan not found")
    return _public_plan(plan)


@app.post("/api/v1/plans/{plan_id}/disruptions")
async def inject_disruption(plan_id: str, req: DisruptionRequest) -> Dict[str, Any]:
    base_plan = PLANS.get(plan_id)
    if base_plan is None:
        raise HTTPException(status_code=404, detail="Plan not found")

    prob = base_plan["_prob"]
    baseline = base_plan["_assignments"]
    event = req.model_dump(exclude={"policy", "alns_iterations", "cold_timelimit_s"})
    if event["event_type"] == "TEMPORAL_SHIFT" and not event.get("block_ids"):
        event["block_ids"] = [0, 1, 2, 3]

    loop = asyncio.get_running_loop()

    def _on_progress(pt: Dict[str, Any]) -> None:
        asyncio.run_coroutine_threadsafe(
            _broadcast(plan_id, {"type": "convergence", "data": pt}), loop
        )

    res = await asyncio.to_thread(
        run_policy,
        req.policy,
        prob,
        baseline,
        event,
        alns_iterations=req.alns_iterations,
        cold_timelimit=req.cold_timelimit_s,
        progress_cb=_on_progress,
    )

    new_prob = apply_disruption_to_problem(prob, event)
    new_plan_id = str(uuid.uuid4())[:8]
    new_plan = _serialize_plan(
        new_plan_id,
        new_prob,
        res["assignments"],
        {
            "instance_id": base_plan["instance_id"],
            "policy": res["policy"],
            "parent_plan_id": plan_id,
            "latency_ms": res["latency_ms"],
            "churn": res["churn"],
            "blast_radius": res["blast_radius"],
            "event": event,
            "convergence": res["convergence"],
        },
    )
    PLANS[new_plan_id] = new_plan

    payload = _public_plan(new_plan)
    await _broadcast(plan_id, {"type": "repair_complete", "plan_id": new_plan_id, "policy": res["policy"], "objective": res["objective"]})
    return payload


@app.post("/api/v1/plans/{plan_id}/compare")
async def compare_all_policies(plan_id: str, req: CompareRequest) -> Dict[str, Any]:
    """Run all three real repair policies on the same disruption and return side-by-side verified metrics."""
    base_plan = PLANS.get(plan_id)
    if base_plan is None:
        raise HTTPException(status_code=404, detail="Plan not found")

    prob = base_plan["_prob"]
    baseline = base_plan["_assignments"]
    event = req.model_dump(exclude={"alns_iterations", "cold_timelimit_s"})
    if event["event_type"] == "TEMPORAL_SHIFT" and not event.get("block_ids"):
        event["block_ids"] = [0, 1, 2, 3]

    new_prob = apply_disruption_to_problem(prob, event)
    results = {}
    for pol in ("naive_local_shift", "warm_start_alns", "cold_restart"):
        res = await asyncio.to_thread(
            run_policy,
            pol,
            prob,
            baseline,
            event,
            alns_iterations=req.alns_iterations,
            cold_timelimit=req.cold_timelimit_s,
        )
        new_plan_id = str(uuid.uuid4())[:8]
        plan_obj = _serialize_plan(
            new_plan_id,
            new_prob,
            res["assignments"],
            {
                "instance_id": base_plan["instance_id"],
                "policy": pol,
                "parent_plan_id": plan_id,
                "latency_ms": res["latency_ms"],
                "churn": res["churn"],
                "blast_radius": res["blast_radius"],
                "event": event,
                "convergence": res["convergence"],
            },
        )
        PLANS[new_plan_id] = plan_obj
        results[pol] = _public_plan(plan_obj)

    return {
        "base_plan_id": plan_id,
        "event": event,
        "policies": results,
    }


@app.get("/api/v1/benchmarks")
def get_benchmarks() -> Dict[str, Any]:
    if not os.path.exists(_BENCHMARK_PATH):
        raise HTTPException(status_code=404, detail="Benchmark results file not generated yet")
    with open(_BENCHMARK_PATH) as f:
        return json.load(f)


@app.get("/api/v1/hidden-test-results")
def get_hidden_test_results() -> Dict[str, Any]:
    res_dir = os.path.join(_ROOT, "hidden_test", "results")
    rows = []
    target_files = [
        "prob_1_final.json",
        "prob_2_cpsat.json",
        "prob_3_tournament.json",
        "prob_4_result.json",
        "prob_5_result.json",
        "prob_6_result.json",
    ]
    for fname in target_files:
        p = os.path.join(res_dir, fname)
        if os.path.exists(p):
            with open(p) as f:
                d = json.load(f)
            d["file"] = fname
            rows.append(d)
    return {"results": rows}


@app.websocket("/api/v1/ws/plans/{plan_id}/stream")
async def plan_stream(websocket: WebSocket, plan_id: str) -> None:
    await websocket.accept()
    SUBSCRIBERS.setdefault(plan_id, []).append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        if plan_id in SUBSCRIBERS and websocket in SUBSCRIBERS[plan_id]:
            SUBSCRIBERS[plan_id].remove(websocket)


# ---------------------------------------------------------------------------
# Serve built React + Vite frontend when available
# ---------------------------------------------------------------------------
if os.path.isdir(_UI_DIST):
    assets_dir = os.path.join(_UI_DIST, "assets")
    if os.path.isdir(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        candidate = os.path.join(_UI_DIST, full_path)
        if full_path and os.path.isfile(candidate):
            return FileResponse(candidate)
        return FileResponse(os.path.join(_UI_DIST, "index.html"))
