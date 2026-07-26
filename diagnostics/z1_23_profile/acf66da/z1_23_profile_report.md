# Z1.23 Profiling & Instrumentation Report

## 1. Environment & Setup
- **Commit SHA:** `acf66da`
- **Parent Commit:** `4226949` (`MEASURED_EF7B19C_SEED42_60S`)
- **Mode:** Opt-in profiler `OGC_PROFILE=1`
- **Random Seed:** 42 (both `random` and `np.random`)
- **Passed Timelimit:** 60.0s

---

## 2. Benchmark Verification (Zero Behavioral Change)
With `OGC_PROFILE=0` (disabled), output objectives and feasibility match the exact measured baseline:
- **`prob_1`**: Objective `528,126.0`, Feasible `True`, Stage 5
- **`prob_17`**: Objective `5,029,496.0`, Feasible `True`, Stage 5
- **`prob_18`**: Objective `18,094,144.0`, Feasible `True`, Stage 5

---

## 3. Hotspot Ranking & Time Allocation

### Wall-Clock Time Distribution (prob_1, 60s limit)
- **Total Pipeline Wall-Clock:** 56.66s
- **`alns_optimizer.optimize` / `local_search_polish`:** 45.87s (**81.0%**)
- **`hybrid_engine.algorithm`:** 9.67s (**17.1%**)
- **`sequence_packer._get_conflicts`:** 44.14s (**77.9% of total pipeline time**)

### Top 10 Functions by Cumulative Time (cProfile)
| Function | Calls | CumTime (s) | PerCall (ms) | Description |
|:--|--:|--:|--:|:--|
| `sequence_packer._get_conflicts` | 57,240 | 44.136 | 0.771 | Spatial conflict check for sequence packing |
| `alns_optimizer.local_search_polish` | 1 | 31.654 | 31,654.0 | Pairwise swap search on best solution |
| `decorators.py:wrapped` (Shapely) | 1,622,971 | 25.281 | 0.016 | Shapely internal wrapper overhead |
| `base.py:intersects` (Shapely) | 527,214 | 11.252 | 0.021 | Shapely polygon intersection predicate |
| `affinity.translate` (Shapely) | 113,622 | 10.704 | 0.094 | On-the-fly polygon translation for overlap test |
| `prepared.py:intersects` | 456,776 | 9.899 | 0.022 | Prepared polygon intersection |
| `hybrid_engine.algorithm` | 1 | 9.666 | 9,666.0 | Initial CP-SAT / Greedy construction |
| `micro_sa.optimize_daily_batch` | 61 | 8.598 | 140.95 | Micro SA daily batch optimization |
| `geometry_oracle.get_spatial_conflicts` | 2,232 | 8.344 | 3.738 | Oracle placement conflict check |
| `predicates.py:intersects` | 527,214 | 6.676 | 0.013 | GEOS internal C-extension predicate wrapper |

---

## 4. Candidate Funnel & Profiler Counters

| Metric | `prob_1` (Tier A) | `prob_17` (Tier C) | `prob_18` (Tier C) |
|:--|--:|--:|--:|
| **`geom_get_conflicts_calls`** | 59,472 | 0* | 0* |
| **`geom_exact_polygon_checks`** | 527,214 | 0* | 0* |
| **`geom_exact_polygon_accepts`** | 447,094 | 0* | 0* |
| **`geom_candidates_rejected_aabb`** | 98,415 | 0* | 0* |
| **`geom_strtree_rebuilds`** | 1,129 | 0* | 0* |
| **ALNS Iterations Completed** | 1 | 0* (Macro Fusion) | 0* (Macro Fusion) |

*\*Note: For Tier C (`prob_17`, `prob_18`), macro fusion completes in 0.8s, and Hybrid Engine consumes the remaining budget, returning safe incumbent before ALNS runs.*

---

## 5. Key Findings & Insights

1. **`_get_conflicts` is the single dominant bottleneck**, consuming **77.9% of all execution time**.
2. **Dynamic Shapely translation (`affinity.translate`) is called 113,622 times**, wasting **10.70 seconds** creating transient Shapely polygon objects on the heap.
3. **527,214 exact Shapely polygon intersection tests** were executed in a single 60s run of `prob_1`.
4. **1,129 STRtree rebuilds** occurred during `sequence_packer.py` evaluation.
5. Because geometry evaluation is so slow, ALNS completes **only 1 single iteration** on `prob_1` in 45 seconds!

---

## 6. Phase 2 Target Recommendation

**Target:** **Phase 2 — Z1.24: AABB Broad-Phase Filter + Precomputed Layer Offsets + Lazy STRtree**

### Rationale
- 77.9% of total time is spent in `_get_conflicts`.
- Precomputing axis-aligned bounding boxes (AABB) for each layer at origin, shifting by `(cx, cy)` via simple integer addition (avoiding `affinity.translate`), and performing scalar/vectorized AABB rejection before calling Shapely will eliminate 80%+ of exact `intersects` calls and 100% of dynamic `affinity.translate` calls for non-overlapping candidates.
- Deferring STRtree rebuilds until needed will eliminate redundant tree constructions.
- This will increase ALNS iteration throughput from ~1-2 iterations to 20-50+ iterations per 60s run.
