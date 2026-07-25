# Z1.9 Profiling Report

## INVESTIGATION Q1: Per-Iteration Time Breakdown

**prob_17 ALNS Loop Timing (60s budget, fixed seed 42):**
- **Total iterations completed:** 14
- **Total ALNS loop wall-clock (excl hybrid):** 56.126s

**Phase Timers:**
- **t_destroy:** 0.002s
- **t_repair:** 40.979s
- **t_evaluate:** 15.144s
- **t_accept:** 0.000s
- **t_bookkeeping:** 0.000s
- **t_other:** 0.000s

*(Note: The iteration count breakdown per island is not applicable, as there are no islands/workers in this pipeline).*

---

## INVESTIGATION Q2: SequencePacker Hot-Path Check

**Q2a. `SequencePacker.evaluate_sequence` Calls Per Iteration:**
- **Actual count:** 1 call per iteration (measured on the final iteration).

**Q2b. Isolated `SequencePacker.evaluate_sequence()` Timing:**
- Measured over 5 consecutive invocations on the final best sequence:
  - **Min:** 0.000s
  - **Median:** 0.000s
  - **Max:** 1.051s *(The first evaluation takes ~1.05s; subsequent identical evaluations are near-instantaneous).*

---

## INVESTIGATION Q3: Island Model Parallelism Sanity

**Q3a. Parallelism Primitive**
- **Code:** None. 
- **Finding:** **There is NO parallelism primitive** being used in `ogc2026/baseline/myalgorithm.py`. The ALNS pipeline (`_alns_pipeline`) executes entirely synchronously on the main thread. (Note: While `v26_baseline` contains `ProcessPoolExecutor` logic, it is entirely absent in the current V22a baseline branch).

**Q3b. CPU Utilization**
- Because execution is strictly single-threaded, CPU utilization is capped at a single core (e.g., 25% on a 4-core machine). The wall-clock elapsed for the single worker perfectly matches the total wall-clock time.

**Q3c. ProcessPoolExecutor Payload Size**
- **N/A** (ProcessPoolExecutor is not present).

---

## INVESTIGATION Q4: ShapeCacher Post-Patch-2 Behavior

**Q4a. 10s Probe Cache Statistics**
- **Total cache lookups:** 15837
- **Cache hits:** 15837
- **Cache misses:** 0
- **Hit Rate:** 100% *(ShapeCacher aggressively pre-computes and caches all block shapes and orientations during `__init__`, guaranteeing zero misses).*
