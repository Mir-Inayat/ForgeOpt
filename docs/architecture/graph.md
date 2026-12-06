# ForgeOpt Code & Dependency Graph

## Current Core Modules (Algorithm)
- **`myalgorithm.py`**: Orchestrator (Multi-Engine Tournament).
  - Dependencies: `hybrid_engine.py`, `sequence_packer.py`, `alns_optimizer.py`, `evaluator.py`, `baseline_greedy.py`.
- **`alns_optimizer.py`**: ALNS (Adaptive Large Neighborhood Search) Engine.
  - Dependencies: `alns_bandit.py`, `sequence_packer.py`.
- **`alns_bandit.py`**: UCB1 Multi-armed bandit for heuristic weighting.
- **`sequence_packer.py`**: Sequence-to-spatial-layout converter.
  - Dependencies: `geometry_oracle.py`.
- **`geometry_oracle.py`**: STRtree R-tree spatial indexing, Polygon predicates, fast-forward evaluation.
  - Dependencies: `shapely`, `numpy`.
- **`hybrid_engine.py`**: Fallback Micro-SA baseline.
- **`evaluator.py` / `utils.py`**: Feasibility checking, Objective (Tardiness, Imbalance) calculations.

## Future Distributed Architecture (ShipyardOS)

### 1. Presentation Layer (Frontend / Digital Twin)
- **`forgeopt-ui`**: Next.js/React + HTML5 Canvas/WebGL.
  - Features: Interactive Layout, Time Scrubber, Disruption Injector, Diff Visualizer.
  - Interfaces: Consumes REST API (scenarios), WebSockets (live telemetry/streaming).

### 2. API Gateway & Orchestration
- **`forgeopt-server`**: FastAPI REST + WebSockets.
  - State Manager: Event ingestion, Blast-Radius Calculator, Plan Versioning.
  - Integration: Triggers async jobs via Celery/Redis.
  - Backed by: PostgreSQL, Redis.

### 3. Distributed Optimization Engine
- **`forgeopt-core`**: Celery / ProcessPool Workers.
  - Tier 1: Warm-Start Reactive ALNS (<3.0s fast repair).
  - Tier 2/3: Multi-Engine Tournament & Parallel Island ALNS (background/cold starts).
  - Feasibility: Stage 5 strict geometry oracle.

### 4. Observability & Data
- **PostgreSQL**: State storage, instances, Plan Diff JSONs.
- **Redis**: Task Queue for Celery.
- **Prometheus / Grafana**: Latency, Churn, Solver Convergence metrics.
