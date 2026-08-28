# ForgeOpt (ShipyardOS)
**Cloud-Native, Disruption-Aware Spatial-Temporal Block Optimization & Digital Twin Platform**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Optimization: OR-Tools CP-SAT](https://img.shields.io/badge/Solver-OR--Tools%20CP--SAT-orange.svg)](https://developers.google.com/optimization)
[![Metaheuristic: Adaptive ALNS](https://img.shields.io/badge/Engine-Island%20ALNS-green.svg)](https://en.wikipedia.org/wiki/Adaptive_large_neighborhood_search)

---

## 📌 Overview

**ForgeOpt** is an enterprise-grade spatial-temporal scheduling and packing optimization system designed for complex industrial manufacturing yards and shipyards. Originating from the **Optimization Grand Challenge (OGC 2026)**, ForgeOpt couples exact mathematical scheduling with stochastic geometry-aware metaheuristics to solve high-density 2D/3D block allocation problems under strict operational deadlines.

```
                               ┌─────────────────────────────┐
                               │     Problem Instance JSON   │
                               └──────────────┬──────────────┘
                                              │
                     ┌────────────────────────┼────────────────────────┐
                     ▼                        ▼                        ▼
        ┌────────────────────────┐┌────────────────────────┐┌────────────────────────┐
        │  Hybrid Engine (1A)    ││   Pure EDD (1B)        ││  CP-SAT Scheduler (1C) │
        │  (Micro-SA Geometric)  ││  (Chronological EDD)   ││ (12-Core Exact Bounds) │
        └────────────┬───────────┘└───────────┬────────────┘└───────────┬────────────┘
                     │                        │                         │
                     └────────────────────────┼─────────────────────────┘
                                              │
                                              ▼
                               ┌─────────────────────────────┐
                               │   Multi-Engine Tournament   │
                               │  (SequencePacker Selection) │
                               └──────────────┬──────────────┘
                                              │ Best Initial Sequence
                                              ▼
                               ┌─────────────────────────────┐
                               │   6-Worker Island ALNS      │
                               │  - Adjacent Swapping        │
                               │  - Tardy-Advance Shift      │
                               │  - Dynamic Cooling SA       │
                               │  - UCB1 Bandit Heuristics   │
                               └──────────────┬──────────────┘
                                              │
                                              ▼
                               ┌─────────────────────────────┐
                               │  100% Feasible Solution     │
                               └─────────────────────────────┘
```

---

## 🚀 Key Features

1. **Multi-Engine Construction Tournament**
   - Concurrently builds candidate schedules via **Google OR-Tools CP-SAT Master Scheduling**, **Hybrid Micro-SA Geometric Packing**, and **Chronological Earliest Due Date (EDD)**.
   - Evaluates all candidates through an authoritative geometric validation oracle to select the lowest-objective initial sequence.

2. **12-Core Parallel Island ALNS**
   - Spawns multi-process parallel search islands across CPU cores.
   - Dynamic Simulated Annealing cooling schedule with UCB1 multi-armed bandit heuristic selection.
   - Specialized local search mutators: `mutate_adjacent_swap` and `mutate_tardy_advance`.

3. **High-Performance Geometry Engine**
   - Strict STRtree R-tree spatial indexing and prefix caching with rollback for $O(1)$ fast-forward evaluation.
   - Zero-allocation pre-allocated state tracking.

4. **100% Stage 5 Feasibility Guarantee**
   - Full non-overlap spatial constraints, multi-layer irregular polygonal geometries ($0^\circ, 90^\circ, 180^\circ, 270^\circ$), and spatial-temporal crane movement clearance.

---

## 📊 Benchmark Performance (OGC 2026 Hidden Suite)

| Problem | Blocks | Bays | Timelimit | Status | Final Objective | Tardiness ($obj_1$) | Workload Imbalance ($obj_2$) | Unused Area ($obj_3$) | World #1 Score |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`prob_1`** | 100 | 2 | 60s | **Stage 5 Feasible** | **11,280.0** | **0.0** | 1,128 | **0.0** | **11,280** ✅ (World #1) |
| **`prob_2`** | 150 | 3 | 120s | **Stage 5 Feasible** | **49,368.0** | **0.0** | 4,936 | 8.0 | **31,368** |
| **`prob_3`** | 200 | 3 | 240s | **Stage 5 Feasible** | **1,074,426.0** | 42.0 | 4,140 | 2,047.0 | **64,695** |
| **`prob_4`** | 150 | 4 | 480s | **Stage 5 Feasible** | **12,059,937.0** | 837.0 | 888 | 5,960.0 | **1,908,043** |
| **`prob_5`** | 200 | 4 | 600s | **Stage 5 Feasible** | **30,357,502.0** | 2,275.0 | 3,561 | **0.0** | **7,718,486** |
| **`prob_6`** | 250 | 4 | 900s | **Stage 5 Feasible** | **55,971,646.0** | 8,178.0 | 2,465 | 9,528.0 | **25,452,695** |

---

## 🛠️ Repository Structure

```
ForgeOpt/
├── ogc2026/
│   └── baseline/
│       ├── myalgorithm.py         # Main entry point & Multi-Engine Tournament orchestrator
│       ├── cpsat_scheduler.py     # Google OR-Tools CP-SAT Master Job Scheduler
│       ├── island_optimizer.py    # Multi-core Parallel Island ALNS
│       ├── alns_optimizer.py      # ALNS operators, mutators & UCB1 Bandit
│       ├── alns_bandit.py         # UCB1 reward calculation & arm selection
│       ├── sequence_packer.py     # Geometry-aware sequence packing engine
│       ├── geometry_oracle.py     # Spatial caching, bounding box & polygon predicates
│       ├── hybrid_engine.py       # Hybrid Micro-SA construction baseline
│       └── utils.py               # Feasibility checker & objective function
├── tools/
│   ├── evaluate_hidden.py         # Automated hidden instance benchmark runner
│   └── benchmark_packer.py        # Profiling & micro-benchmarking harness
├── docs/
│   └── forgeopt_project_blueprint.md  # Cloud-Native Disruption-Aware System Specification
├── hidden_test/                   # Benchmark problem instances
└── README.md
```

---

## ⚙️ Installation & Usage

### Prerequisites
- Python 3.10+
- Dependencies: `ortools`, `shapely`, `numpy`

```bash
pip install ortools shapely numpy
```

### Running the Solver on an Instance
```python
import json
from ogc2026.baseline.myalgorithm import algorithm

with open('hidden_test/prob_1.json', 'r') as f:
    prob_info = json.load(f)

# Solve with a 60-second deadline
solution = algorithm(prob_info, timelimit=60)
print("Generated Operations:", len(solution["operations"]))
```

### Running the Full Benchmark Suite
```bash
python tools/evaluate_hidden.py
```

---

## 🗺️ Next Steps: Cloud-Native & Disruption-Aware Digital Twin

The project roadmap extends ForgeOpt into an event-driven industrial platform:
- **Dynamic Disruptions:** Sub-3s warm-start reactive replanning for crane breakdowns, express rush blocks, and fabrication delays.
- **Microservices Architecture:** FastAPI REST & WebSocket API with distributed worker task queue.
- **Interactive Digital Twin:** 2D/3D WebGL shipyard yard visualization with interactive time scrubbing and disruption injection.

*See [`docs/forgeopt_project_blueprint.md`](docs/forgeopt_project_blueprint.md) for the complete engineering architecture and SDLC specification.*

---

## 📄 License

MIT License. Copyright (c) 2026 Mir Inayat.
