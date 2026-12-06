import asyncio
import os
import uuid
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(
    title="ForgeOpt (ShipyardOS) API",
    version="1.0.0",
    description="A Cloud-Native, Disruption-Aware Spatial-Temporal Block Optimization & Digital Twin Platform."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class InstanceUpload(BaseModel):
    name: Optional[str] = None
    bays: List[Dict[str, Any]] = []
    blocks: List[Dict[str, Any]] = []

class InstanceResponse(BaseModel):
    instance_id: uuid.UUID
    status: str

class OptimizationRequest(BaseModel):
    instance_id: uuid.UUID
    time_budget_seconds: int = 60

class JobResponse(BaseModel):
    job_id: uuid.UUID
    plan_id: uuid.UUID
    status: str

class BlockState(BaseModel):
    block_id: str
    x: float
    y: float
    t_start: float
    t_end: float
    bay_id: str

class PlanState(BaseModel):
    plan_id: uuid.UUID
    blocks: List[BlockState] = []

class DisruptionEvent(BaseModel):
    event_id: uuid.UUID
    event_type: str
    timestamp: float
    
    class Config:
        extra = "allow"

@app.post("/api/v1/instances", response_model=InstanceResponse, status_code=201)
async def upload_instance(instance: InstanceUpload):
    return InstanceResponse(
        instance_id=uuid.uuid4(),
        status="created"
    )

@app.post("/api/v1/plans", response_model=JobResponse, status_code=202)
async def start_optimization(request: OptimizationRequest):
    return JobResponse(
        job_id=uuid.uuid4(),
        plan_id=uuid.uuid4(),
        status="accepted"
    )

@app.get("/api/v1/plans/{plan_id}", response_model=PlanState)
async def get_plan(plan_id: uuid.UUID):
    return PlanState(
        plan_id=plan_id,
        blocks=[
            BlockState(block_id="B1", x=10.0, y=20.0, t_start=0, t_end=100, bay_id="BAY_A"),
            BlockState(block_id="B2", x=30.0, y=40.0, t_start=50, t_end=150, bay_id="BAY_A")
        ]
    )

@app.post("/api/v1/plans/{plan_id}/disruptions", response_model=JobResponse, status_code=202)
async def trigger_disruption(plan_id: uuid.UUID, event: DisruptionEvent):
    return JobResponse(
        job_id=uuid.uuid4(),
        plan_id=plan_id,
        status="accepted"
    )

@app.websocket("/api/v1/ws/plans/{plan_id}/stream")
async def websocket_stream(websocket: WebSocket, plan_id: uuid.UUID):
    await websocket.accept()
    try:
        iteration = 0
        while True:
            data = {
                "iteration": iteration,
                "objective_value": max(100 - iteration * 2, 10),
                "operator_stats": {
                    "destroy_weight": 0.4,
                    "repair_weight": 0.6,
                    "acceptance_ratio": 0.3
                },
                "blocks": [
                    {"block_id": "B1", "x": 10.0 + (iteration * 0.1), "y": 20.0, "t_start": 0, "t_end": 100, "bay_id": "BAY_A"}
                ],
                "blast_radius": [] if iteration < 5 else [{"x_min": 0, "x_max": 50, "y_min": 0, "y_max": 50}]
            }
            await websocket.send_json(data)
            iteration += 1
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        print(f"Client disconnected from plan stream {plan_id}")

# Mount forgeopt-ui static files at root for web dashboard
ui_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "forgeopt-ui"))
if os.path.isdir(ui_dir):
    app.mount("/", StaticFiles(directory=ui_dir, html=True), name="ui")

