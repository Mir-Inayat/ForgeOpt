# ForgeOpt (ShipyardOS)
**Cloud-Native, Disruption-Aware Spatial-Temporal Block Optimization & Digital Twin Platform**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Optimization: OR-Tools CP-SAT](https://img.shields.io/badge/Solver-OR--Tools%20CP--SAT-orange.svg)](https://developers.google.com/optimization)
[![Metaheuristic: Adaptive ALNS](https://img.shields.io/badge/Engine-Island%20ALNS-green.svg)](https://en.wikipedia.org/wiki/Adaptive_large_neighborhood_search)

---

## 📌 Overview

**ForgeOpt (ShipyardOS)** is an enterprise-grade, event-driven spatial-temporal scheduling and packing optimization system designed for complex industrial manufacturing yards and shipyards. Originating from the **Optimization Grand Challenge (OGC 2026)**, ForgeOpt couples exact mathematical scheduling with stochastic geometry-aware metaheuristics to solve high-density 2D/3D block allocation problems under strict operational deadlines.

ShipyardOS extends the core solver into a fully disruption-aware microservices platform. It features a robust REST API for global optimization and disruption management, paired with a WebSocket stream for real-time Digital Twin telemetry.

---

## 🚀 Key Features

1. **Event-Driven Architecture**
   - Cloud-native microservices exposing REST endpoints for instance upload, plan generation, and disruption handling.
   - Real-time WebSocket streaming for Digital Twin telemetry (convergence curves, live layouts).

2. **Sub-3s Disruption-Aware Reactive Replanning**
   - Warm-Start Reactive ALNS architecture repairs schedules dynamically against crane failures, rush blocks, and delays.
   - Blast Radius logic isolates the affected sub-problem to eliminate operational churn.

3. **Multi-Engine Construction Tournament**
   - Concurrently builds candidate schedules via **Google OR-Tools CP-SAT Master Scheduling**, **Hybrid Micro-SA Geometric Packing**, and **Chronological Earliest Due Date (EDD)**.

4. **12-Core Parallel Island ALNS**
   - Spawns multi-process parallel search islands across CPU cores with Dynamic Simulated Annealing and UCB1 multi-armed bandit heuristic selection.

---

## 🌐 API Endpoints

The ShipyardOS platform provides a robust API for interacting with the optimization engine.

### REST Endpoints
- `POST /api/v1/instances` - Upload a new shipyard instance (yard layout, blocks, crane configs).
- `POST /api/v1/plans` - Start a global optimization job.
- `GET /api/v1/plans/{plan_id}` - Retrieve the full spatial-temporal coordinate allocation for a plan.
- `POST /api/v1/plans/{plan_id}/disruptions` - Inject a disruption event to trigger Warm-Start Reactive ALNS replanning.

### WebSocket Stream
- `GET /api/v1/ws/plans/{plan_id}/stream` - Subscribe to live telemetry, including solver convergence curves, operator statistics, live block layout coordinates, and blast radius boundaries.

---

## 💥 Disruption Events

The system supports targeted replanning for real-world disruptions. Disruption payloads follow these structures:

### 1. Resource Outage (Crane Failure)
```json
{
  "event_id": "uuid",
  "event_type": "RESOURCE_OUTAGE",
  "timestamp": 1690000000,
  "bay_id": "BAY-1",
  "crane_id": "CRANE-A",
  "start_time": 100,
  "end_time": null,
  "speed_factor": 0.0
}
```

### 2. Dynamic Injection (Rush Block)
```json
{
  "event_id": "uuid",
  "event_type": "DYNAMIC_INJECTION",
  "timestamp": 1690000000,
  "block": {
    "block_id": "RUSH-01",
    "width": 10.5,
    "height": 5.0,
    "release_time": 150,
    "due_date": 500
  }
}
```

### 3. Temporal Shift (Delay/Early Release)
```json
{
  "event_id": "uuid",
  "event_type": "TEMPORAL_SHIFT",
  "timestamp": 1690000000,
  "block_id": "BLK-10",
  "new_release_time": 200,
  "new_due_date": 600
}
```

### 4. Spatial Throttling (Zone Restriction)
```json
{
  "event_id": "uuid",
  "event_type": "SPATIAL_THROTTLING",
  "timestamp": 1690000000,
  "bay_id": "BAY-2",
  "x_min": 10.0,
  "y_min": 0.0,
  "x_max": 30.0,
  "y_max": 20.0,
  "start_time": 100,
  "end_time": 300
}
```

---

## 🛠️ Repository Structure

```
ForgeOpt/
├── api/                   # FastAPI application and routing
├── ogc2026/
│   └── baseline/          # Core optimization engine
├── docs/
│   ├── architecture/      # ADRs and API contracts
│   └── runbook.md         # Operational runbook and Docker instructions
├── docker-compose.yml     # Multi-container orchestration
└── README.md
```

---

## ⚙️ Running ShipyardOS

ShipyardOS has migrated to a containerized event-driven architecture. Please refer to the [Runbook](docs/runbook.md) for detailed instructions on using `docker-compose` to spin up the API, worker nodes, and interacting with the system.

---

## 📄 License

MIT License. Copyright (c) 2026 Mir Inayat.
