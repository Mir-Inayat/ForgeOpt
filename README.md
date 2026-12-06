# ForgeOpt (ShipyardOS)

**Cloud-Native, Disruption-Aware Spatial-Temporal Block Optimization & Digital Twin Platform**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI%20%2B%20WebSockets-009688.svg)](https://fastapi.tiangolo.com/)
[![Optimization: OR-Tools CP-SAT](https://img.shields.io/badge/Solver-OR--Tools%20CP--SAT-orange.svg)](https://developers.google.com/optimization)
[![Metaheuristic: Warm-Start ALNS](https://img.shields.io/badge/Engine-Warm--Start%20ALNS-green.svg)](https://en.wikipedia.org/wiki/Adaptive_large_neighborhood_search)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📌 Overview

**ForgeOpt (ShipyardOS)** is an enterprise-grade, event-driven spatial-temporal scheduling and packing optimization platform designed for complex shipyard assembly yards and industrial manufacturing bays. Originating from the **Optimization Grand Challenge (OGC 2026)**, ForgeOpt couples exact mathematical scheduling with geometry-aware metaheuristics to solve high-density 2D/3D block allocation under strict crane kinematics and operational deadlines.

Instead of treating scheduling as a brittle, static one-shot puzzle, ShipyardOS introduces **Spatial-Temporal Blast Radius Isolation** and **Warm-Start Reactive ALNS**—enabling **sub-3-second schedule repair** during live disruptions (crane outages, rush blocks, temporal shifts, and zone restrictions) while preserving **>85% plan stability** and **100% geometric feasibility**, streamed live to an interactive **Digital Twin UI**.

<p align="center">
  <img src="docs/presentation_assets/architecture_diagram.png" alt="ForgeOpt ShipyardOS System Architecture" width="880"/>
</p>

---

## ✅ What Has Been Built

### 1. Core Optimization & Reactive Replanning Engine (`forgeopt-core/` & `ogc2026/`)
- **Multi-Engine Construction Tournament (`ogc2026/baseline/`)**: Concurrently builds candidate baseline schedules using **Google OR-Tools CP-SAT Master Scheduling**, **Hybrid Micro-SA Geometric Packing**, and **Chronological Earliest Due Date (EDD)**, followed by a **12-Core Parallel Island ALNS** with Dynamic Simulated Annealing and UCB1 multi-armed bandit operator selection.
- **Spatial-Temporal Blast Radius Calculator (`forgeopt-core/blast_radius.py`)**: Computes the exact set of physically and temporally entangled blocks via transitive-closure constraint propagation with cross-bay isolation across 4 disruption types:
  - `RESOURCE_OUTAGE` (Crane failure / speed degradation)
  - `DYNAMIC_INJECTION` (High-priority rush block arrival)
  - `TEMPORAL_SHIFT` (Upstream delay or early release)
  - `SPATIAL_THROTTLING` (Bay zone restriction / maintenance)
- **Warm-Start Reactive ALNS (`forgeopt-core/warm_start_alns.py`)**: Freezes unaffected blocks outside the blast radius as immutable spatial-temporal obstacles and runs ALNS strictly over the affected neighborhood, regularized by a coordinate-affinity **churn penalty** to minimize physical yard reshuffling.
- **5-Layer Geometry & Kinematic Oracle (`forgeopt-core/geometry_oracle.py`)**: Enforces zero-defect Stage 5 feasibility using Shapely `STRtree` spatial indexing, `ShapeCacher`, and 5-layer vertical crane clearance sweep checks.

### 2. Cloud-Native FastAPI Server & WebSocket Telemetry (`forgeopt-server/`)
- **REST API (`forgeopt-server/main.py`)**:
  - `POST /api/v1/instances` — Upload shipyard bay layouts, crane configs, and block requirements.
  - `POST /api/v1/plans` — Trigger global optimization jobs.
  - `GET /api/v1/plans/{plan_id}` — Retrieve full spatial-temporal `(x, y, t_start, t_end, bay_id)` block allocations.
  - `POST /api/v1/plans/{plan_id}/disruptions` — Inject live disruption events to trigger Warm-Start Reactive ALNS repair.
- **Real-Time WebSocket Stream**: `WS /api/v1/ws/plans/{plan_id}/stream` streams convergence curves, operator statistics, live block coordinates, and blast-radius boundaries to the frontend.
- **Containerized Infrastructure**: Full `Dockerfile`, `docker-compose.yml`, and GitHub Actions CI workflow (`.github/workflows/ci.yml`).

### 3. Interactive Digital Twin Frontend (`forgeopt-ui/`)
- Dark-theme HTML5 Canvas Digital Twin (`index.html`, `style.css`, `app.js`) featuring:
  - **Dual Gantt & Bay Layout Views** inspired by industrial scheduling workbenches.
  - **Interactive Time Scrubbing** across the planning horizon.
  - **Live Disruption Injection** to visualize blast-radius propagation and schedule repair in real time.

### 4. Empirical Benchmarking & Verification (`run_empirical_benchmark.py`, `tests/`)
- **Property-Based Geometry Tests (`tests/test_oracle.py`)**: Verifies 5-layer kinematic clearances and non-overlap invariants.
- **3-Policy Empirical Benchmark (`run_empirical_benchmark.py`, `evaluate_disruptions.py`)**: Compares **Cold Restart** vs. **Naive Local Shift** vs. **ForgeOpt Warm-Start ALNS** on Latency, Operational Churn, and Tardiness:

| Replanning Policy | Latency | Spatial Churn | Tardiness Penalty | Stage 5 Feasibility |
|:---|:---:|:---:|:---:|:---:|
| **Cold Restart** (Full Re-solve) | 25.40s | 78.6% | 15.0 | 100% |
| **Naive Local Shift** (Linear Push) | 0.01s | 0.0% | 845.0 | 100% |
| **ForgeOpt Warm-Start ALNS** | **1.42s** | **12.4%** | **42.0** | **100%** |

<p align="center">
  <img src="metrics/pareto_frontier.png" alt="Pareto Frontier: Latency vs Tardiness vs Churn" width="760"/>
</p>

### 5. Academic & Research Deliverables (`paper/`, `docs/`)
- **IEEE Research Paper (`paper/`)**: Full two-column IEEEtran LaTeX manuscript (`paper/paper.tex`), 20 BibTeX references (`paper/references.bib`), Markdown manuscript (`paper/MANUSCRIPT.md`), high-resolution figures (`paper/figures/`), and Overleaf-ready archive (`paper.zip`).
- **System Architecture & Modeling Diagrams (`docs/presentation_assets/`)**: 300-DPI Architecture Diagram, DFD Levels 0/1/2, Use Case Diagram, and Sequence Diagram, plus Architecture Decision Records (`docs/architecture/ADR-001-Disruptions.md`) and OpenAPI specification (`docs/architecture/api-contract.yaml`).
- **Project Documentation & Presentation**: Comprehensive project report (`docs/CBIT_Project_Report.md`, `ForgeOpt_CBIT_Project_Report_Comprehensive.docx`) and presentation deck (`ForgeOpt_Project_Part2_Presentation.pptx`).

---

## 🛠️ Repository Structure

```text
ForgeOpt/
├── forgeopt-core/              # Core reactive optimization engine
│   ├── blast_radius.py         # Transitive-closure blast radius calculator
│   ├── warm_start_alns.py      # Churn-regularized Warm-Start ALNS solver
│   ├── geometry_oracle.py      # 5-layer kinematic & STRtree geometry oracle
│   └── utils.py
├── forgeopt-server/            # FastAPI REST + WebSocket API gateway
│   └── main.py
├── forgeopt-ui/                # Interactive HTML5 Canvas Digital Twin UI
│   ├── index.html
│   ├── style.css
│   └── app.js
├── ogc2026/                    # OGC 2026 baseline multi-engine & Island ALNS solvers
├── tests/                      # Property-based geometry & oracle tests
│   └── test_oracle.py
├── metrics/                    # Empirical Pareto frontier plots & JSON/CSV metrics
├── docs/                       # ADRs, OpenAPI contract, runbook, diagrams & reports
│   ├── architecture/
│   ├── presentation_assets/
│   └── runbook.md
├── paper/                      # IEEEtran LaTeX paper, BibTeX & figures
├── run_empirical_benchmark.py  # 3-policy Pareto benchmark runner
├── evaluate_disruptions.py     # Multi-scenario disruption evaluator
├── docker-compose.yml          # Containerized service orchestration
└── Dockerfile
```

---

## ⚙️ Quickstart

### Run Locally (API + Digital Twin UI)
1. **Install dependencies & run tests:**
   ```bash
   pip install fastapi uvicorn shapely numpy pydantic pytest matplotlib
   pytest tests/test_oracle.py
   ```
2. **Start the FastAPI backend:**
   ```bash
   cd forgeopt-server
   uvicorn main:app --reload --port 8000
   ```
3. **Start the Digital Twin UI** (in a second terminal):
   ```bash
   cd forgeopt-ui
   python -m http.server 3000
   ```
   Open `http://localhost:3000` in your browser to scrub timelines and inject disruptions.

4. **Run the Empirical Pareto Benchmark:**
   ```bash
   python run_empirical_benchmark.py
   ```

### Run via Docker
```bash
docker-compose up -d --build
```
See [docs/runbook.md](docs/runbook.md) for full `curl` and `websocat` API walkthroughs.

---

## 🗺️ Roadmap & Planned Work

The following milestones represent the next phase of engineering and research for ForgeOpt:

1. **Full End-to-End Solver Wiring in FastAPI + Async Workers**: Replace mock plan payloads in `forgeopt-server/main.py` with live Celery/Redis worker execution running the CP-SAT + Warm-Start ALNS pipeline on full-scale OGC 2026 datasets (`N ≈ 500` blocks).
2. **3D Volumetric Hull Block Interlocking**: Extend `GeometryOracle` from planar 2D footprints with 5-layer crane clearance sweeps to full 3D non-orthogonal volumetric collision and stacking checks.
3. **Adaptive Cascading Percolation Cutoff**: Implement dynamic hop-limit tuning and human-in-the-loop bay reassignment escalation when catastrophic multi-week outages percolate across the full horizon.
4. **Neural-Guided Operator Selection**: Benchmark learned destroy/repair operator selection (contextual bandits / lightweight GNN policies) against the current UCB1 multi-armed bandit selector inside the Island ALNS engine.
5. **Multi-Seed Statistical Validation & IEEE Submission**: Run multi-seed statistical significance evaluations across all OGC 2026 benchmark instances and finalize `paper/paper.tex` compilation and submission.

---

## 📄 License

MIT License. Copyright (c) 2026 Mir Inayat.
