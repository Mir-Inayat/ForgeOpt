# ForgeOpt — OGC 2026 Shipyard Block Scheduling & Reactive Replanning

Spatial-temporal optimization solver and **real, zero-mock reactive replanning platform** for the **Optimization Grand Challenge (OGC 2026)** shipyard block scheduling and packing problem.

Every baseline plan, disruption repair, and benchmark metric is validated directly against the unmodified official [`ogc2026/baseline/utils.py`](ogc2026/baseline/utils.py) `check_feasibility` validator.

---

## Architecture

1. **OGC 2026 Batch Solver ([`ogc2026/baseline/`](ogc2026/baseline/))**
   - **Stage 1 — Multi-Engine Construction Tournament**: Hybrid constructive engine (`hybrid_engine.py`), Earliest Due Date ordering (`myalgorithm.py`), and OR-Tools CP-SAT seeds (`cpsat_scheduler.py`).
   - **Stage 2 — Parallel Island ALNS**: Multiprocessing ALNS (`island_optimizer.py`, `alns_optimizer.py`) with a UCB1 multi-armed bandit (`alns_bandit.py`) for operator selection.
   - **Geometry & Safety**: `GeometryOracle` & `ShapeCacher` (`geometry_oracle.py`) with AABB broad-phase rejection, rectangle fast path, and exact Shapely intersection checks; 1.5s deadline buffer and deterministic greedy fallback (`baseline_greedy.py`).

2. **Real Reactive Replanning Engine ([`forgeopt_core/`](forgeopt_core/))**
   Reuses `ogc2026/baseline/` directly (no duplicate `utils.py`, no mocks):
   - **`blast_radius.py`**: Spatial-temporal transitive-closure blast radius using exact Shapely polygon overlap across `TEMPORAL_SHIFT`, `RESOURCE_OUTAGE`, `SPATIAL_THROTTLING`, and `DYNAMIC_INJECTION`.
   - **`repair_policies.py`**: Three real repair policies—`naive_local_shift`, `warm_start_alns` (freezes unaffected blocks as immutable obstacles and runs destroy-and-repair SA strictly inside the blast radius), and `cold_restart` (full re-solve via `myalgorithm.algorithm`).
   - **`benchmark.py`**: Reproducible benchmark harness writing raw JSON results to [`benchmarks/reactive_benchmark_results.json`](benchmarks/reactive_benchmark_results.json).

3. **FastAPI + WebSocket Server ([`forgeopt_server/main.py`](forgeopt_server/main.py))**
   - `GET /api/v1/health`, `GET /api/v1/instances`
   - `POST /api/v1/plans`, `GET /api/v1/plans/{plan_id}`
   - `POST /api/v1/plans/{plan_id}/disruptions` (runs real repair + returns verified plan & blast radius)
   - `POST /api/v1/plans/{plan_id}/compare` (side-by-side live run of all 3 policies)
   - `GET /api/v1/benchmarks`, `GET /api/v1/hidden-test-results`
   - `WS /api/v1/ws/plans/{plan_id}/stream` (live convergence events)
   - Serves the built React + Vite + Tailwind SPA from `forgeopt_ui/dist`.

4. **Landing Page & Interactive Digital Twin UI ([`forgeopt_ui/`](forgeopt_ui/))**
   React + Vite + Tailwind app featuring:
   - Technical landing page displaying live verified results from the API.
   - HTML5 Canvas Digital Twin rendering exact translated polygon layers, restricted zones, and blast-radius highlights with a day-by-day time scrubber.
   - Interactive Gantt timeline, live disruption injection, and side-by-side 3-policy comparison.

---

## Verified Results

### 1. Saved OGC 2026 Solutions
- **24 / 24** saved solutions in `solutions/` pass `utils.check_feasibility` (Stage 5).

### 2. Hidden Test Suite (`hidden_test/results/`)
| Instance | Result File | Time Limit | Feasible | Stage | Objective | Tardiness (`obj1`) | Elapsed (s) |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| `prob_1` | `prob_1_final.json` | 60s | `true` | 5 | **11,280** | **0** | 54.73 |
| `prob_2` | `prob_2_cpsat.json` | 120s | `true` | 5 | 31,368 | **0** | 116.21 |
| `prob_3` | `prob_3_tournament.json` | 240s | `true` | 5 | 1,022,051 | 37 | 229.00 |
| `prob_4` | `prob_4_result.json` | 480s | `true` | 5 | 12,059,937 | 837 | 472.74 |
| `prob_5` | `prob_5_result.json` | 600s | `true` | 5 | 30,357,502 | 2,275 | 594.44 |
| `prob_6` | `prob_6_result.json` | 900s | `true` | 5 | 55,971,646 | 8,178 | 4,894.63\* |

*(\*That saved `prob_6` run exceeded the 900s limit—kept transparently rather than omitted.)*

### 3. Reproducible 3-Policy Reactive Benchmark
Generated directly by `python3 -m forgeopt_core.benchmark` (saved in [`benchmarks/reactive_benchmark_results.json`](benchmarks/reactive_benchmark_results.json), **9 / 9 Stage 5 FEASIBLE**):

| Policy | Avg Latency | Avg Spatial Churn | Avg Tardiness (`obj1`) | Avg Objective | Feasibility |
|:---|:---:|:---:|:---:|:---:|:---:|
| **Naive Local Shift** | 0.26s | 0.0% | 322.33 | 9,481,224 | 3/3 PASS |
| **Warm-Start ALNS** | **4.46s** | **10.7%** | **143.67** | **4,310,559** | **3/3 PASS** |
| **Cold Restart** | 9.55s | 94.3% | 163.33 | 4,773,624 | 3/3 PASS |

*(Numbers vary by instance and disruption type; inspect the per-scenario JSON for exact traces.)*

---

## Local Quickstart

```bash
# 1. Install Python deps
pip install -r requirements.txt

# 2. Run all tests (geometry parity, reactive core, FastAPI integration)
pytest tests/ ogc2026/baseline/tests/test_ab_bandit_serialization.py -v

# 3. Re-run the reproducible 3-policy benchmark
python3 -m forgeopt_core.benchmark

# 4. Build the React UI & launch the unified server
cd forgeopt_ui && npm install && npm run build && cd ..
uvicorn forgeopt_server.main:app --host 0.0.0.0 --port 8000
```

## Docker / Railway Deployment
Configured via [`Dockerfile`](Dockerfile) (multi-stage Node 22 + Python 3.12 build) and [`railway.json`](railway.json) with `/api/v1/health` healthcheck.
