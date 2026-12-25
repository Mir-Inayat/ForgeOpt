# ForgeOpt — OGC 2026 Shipyard Block Scheduling Solver

Spatial-temporal optimization solver for the **Optimization Grand Challenge (OGC 2026)** shipyard block scheduling and packing problem.

Given a set of shipyard bays and irregular, layered 2D polygon blocks, the solver assigns each block a bay, `(x, y)` coordinates, orientation, entry day, and exit day while respecting boundary, collision, and crane-access layer constraints. The objective minimizes a weighted sum of tardiness, workload balance, and bay preference penalties within strict per-instance wall-clock limits (60s–900s).

---

## Architecture (`ogc2026/baseline/`)

Entry point: `algorithm(prob_info, timelimit)` in [`ogc2026/baseline/myalgorithm.py`](ogc2026/baseline/myalgorithm.py).

1. **Stage 1 — Multi-Engine Construction Tournament**
   Generates candidate initial schedules using complementary paradigms and evaluates them through a shared `SequencePacker`:
   - **Hybrid Construction Engine** (`hybrid_engine.py`): geometry-aware constructive placement with local search (`micro_sa.py`).
   - **Earliest Due Date (EDD)** ordering (`myalgorithm.py`): deterministic due-date baseline respecting bay preferences and bounding-box fit.
   - **OR-Tools CP-SAT Seeding** (`cpsat_scheduler.py`): constraint programming seeds for scheduling structure.
   *(Earlier Logic-based Benders experiments are retained in `benders_master.py` / `benders_sub.py` for reference.)*

2. **Stage 2 — Parallel Island ALNS**
   Refines the best tournament incumbent using Adaptive Large Neighborhood Search (`alns_optimizer.py`, `island_optimizer.py`) running across parallel worker processes (up to 6 CPU workers), with a **UCB1 multi-armed bandit** (`alns_bandit.py`) for destroy/repair operator selection.

3. **Geometry Oracle & Strict Time-Limit Enforcement**
   - **`GeometryOracle` & `ShapeCacher`** (`geometry_oracle.py`): caches oriented polygon footprints and uses axis-aligned bounding box (AABB) broad-phase rejection and a rectangle fast path before Shapely polygon intersection checks.
   - **Feasibility & Deadline Safety** (`myalgorithm.py`, `utils.py`): reserves a **1.5s deadline buffer** before the hard time limit, validates the final schedule with the official `utils.check_feasibility`, and falls back to a deterministic greedy baseline (`baseline_greedy.py`) if needed so the solver never returns an infeasible or timed-out solution.

### Core Dependencies
- **Python 3.10+**
- **Shapely** (`>=2.0.0`) — polygon geometry and `STRtree` spatial indexing
- **Google OR-Tools** (`>=9.8`) — CP-SAT constraint programming seeds
- **NumPy** (`>=1.24.0`) — numerical utilities
- **pytest** (`>=8.0.0`) — unit and geometry-parity tests

---

## Repository Structure

```text
ForgeOpt/
├── ogc2026/
│   ├── baseline/                # Primary solver implementation
│   │   ├── myalgorithm.py       # Entry point: tournament + parallel Island ALNS
│   │   ├── hybrid_engine.py     # Geometry-aware constructive engine
│   │   ├── cpsat_scheduler.py   # OR-Tools CP-SAT seeding
│   │   ├── alns_optimizer.py    # ALNS metaheuristic and repair/destroy operators
│   │   ├── alns_bandit.py       # UCB1 multi-armed bandit operator selector
│   │   ├── island_optimizer.py  # Multiprocessing parallel island runner
│   │   ├── sequence_packer.py   # Shared sequence-to-schedule decoder
│   │   ├── geometry_oracle.py   # Cached shapes, AABB/rect fast path, collision oracle
│   │   ├── baseline_greedy.py   # Deterministic greedy fallback
│   │   ├── utils.py             # Official feasibility checker & scoring (unmodified)
│   │   ├── benchmarks/          # Rebaseline & A/B benchmark scripts and JSON results
│   │   └── tests/               # Bandit serialization & Regret-2 telemetry tests
│   ├── alg_tester/              # Official OGC 2026 tester UI
│   ├── ogc2026_env.yml          # Official conda environment spec
│   ├── REPORT.md                # Move 1c evaluation notes (rejected due to regression)
│   └── REPORT_TIERED_BASELINE.md
├── tests/
│   └── test_oracle.py           # Strict compliance & utils.check_collisions parity tests
├── train/                       # Training instances (prob_1..prob_20)
├── train2/                      # Additional training instances (prob_21..prob_40)
├── solutions/                   # 24 saved feasible solutions
├── hidden_test/                 # Hidden test instances, stage report & saved result JSONs
├── requirements.txt
└── .github/workflows/ci.yml
```

---

## Verified Results

All results below are directly verifiable from files in this repository.

### Feasibility Across Saved Solutions
- **24 / 24** saved solutions in `solutions/` pass the official `utils.check_feasibility` validator (verified in CI/local check below).

### Hidden Test Suite (Saved Runs in `hidden_test/results/`)
| Instance | Result File | Time Limit | Feasible | Stage | Objective | Tardiness (`obj1`) | Elapsed (s) |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| `prob_1` | `prob_1_final.json` | 60s | `true` | 5 | **11,280** | **0** | 54.73 |
| `prob_2` | `prob_2_cpsat.json` | 120s | `true` | 5 | 31,368 | **0** | 116.21 |
| `prob_3` | `prob_3_tournament.json` | 240s | `true` | 5 | 1,022,051 | 37 | 229.00 |
| `prob_4` | `prob_4_result.json` | 480s | `true` | 5 | 12,059,937 | 837 | 472.74 |
| `prob_5` | `prob_5_result.json` | 600s | `true` | 5 | 30,357,502 | 2,275 | 594.44 |
| `prob_6` | `prob_6_result.json` | 900s | `true` | 5 | 55,971,646 | 8,178 | 4,894.63* |

*(\*Note: On that saved `prob_6` run, elapsed wall time exceeded the 900s limit — kept transparently rather than omitted. Exact component breakdowns are in each JSON file under `hidden_test/results/`.)*

---

## Quickstart

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run unit tests
```bash
pytest tests/ ogc2026/baseline/tests/test_ab_bandit_serialization.py -v
```
*(Note: `ogc2026/baseline/tests/test_regret2_telemetry.py` contains longer CLI integration tests intended to be run from `ogc2026/baseline/`.)*

### 3. Verify all saved solutions against the official validator
```bash
python3 -c "
import sys, os, json, glob
sys.path.insert(0, 'ogc2026/baseline')
from utils import check_feasibility

probs = {os.path.basename(p).replace('.json', ''): p
         for d in ('train', 'train2') for p in glob.glob(f'{d}/prob_*.json')}
sols = sorted(glob.glob('solutions/prob_*_sol.json'))
passed = sum(1 for sp in sols
             if check_feasibility(json.load(open(probs[os.path.basename(sp).replace('_sol.json', '')])),
                                  json.load(open(sp)))['feasible'])
print(f'{passed}/{len(sols)} feasible')
"
```

### 4. Run the solver on a single instance
```bash
python3 -c "
import sys, json
sys.path.insert(0, 'ogc2026/baseline')
import myalgorithm, utils

prob = json.load(open('train/prob_1.json'))
sol = myalgorithm.algorithm(prob, timelimit=60)
print(utils.check_feasibility(prob, sol))
"
```

---

## Known Limitations & Engineering Lessons

- **Spatial index rebuild overhead**: `GeometryOracle` rebuilds its Shapely `STRtree` on added blocks rather than using an incremental index or native spatial structure. Moving the hot decoder/geometry loop to C++ or Rust would substantially increase ALNS iteration throughput within 60s budgets.
- **Failed experiments documented honestly**: See [`ogc2026/REPORT.md`](ogc2026/REPORT.md) for the rejected Move 1c Q-floor fallback experiment (regression on P3 seed 29 due to iteration-based countdown latching).
- **Cleanup note**: Earlier experimental prototypes (FastAPI/UI stubs, mock disruption benchmarks), scratch folders, raw server logs, and `.zip` snapshots were removed during repository cleanup to keep the repository focused on the working, testable OGC 2026 solver.
