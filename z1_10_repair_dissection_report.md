# Z1.10 Repair Operator Dissection Report

## INVESTIGATION Q1: What Runs Inside Repair?

**Q1a. Registered Repair Operators on Tier C (prob_17)**
1. **`alns_optimizer.py` — `repair_greedy_insertion`**
   - **Description:** Inserts ripped blocks randomly into the sequence at a random valid bay and orientation.
   - **Calls SequencePacker:** **NO** (Does not evaluate candidate sequences internally).
2. **`alns_optimizer.py` — `repair_regret_2_insertion`**
   - **Description:** Tests multiple insertion indices for ripped blocks, calculating regret scores to place blocks where alternative placements are most costly.
   - **Calls SequencePacker:** **YES** (Calls `local_packer.evaluate_sequence(temp_seq)` heavily to evaluate candidates).
3. **`alns_optimizer.py` — `alns_slack_pack_repair`**
   - **Description:** A slack-budget heuristic that attempts to delay non-critical blocks using a standalone `GeometryOracle` for collision checking.
   - **Calls SequencePacker:** **NO** (Uses `GeometryOracle` directly, avoiding `SequencePacker.evaluate_sequence`).

**Q1b. Most Invoked Operator Instrumentation**
Both `repair_regret_2_insertion` and `alns_slack_pack_repair` were invoked exactly 5 times in the 60s window. Since `repair_regret_2_insertion` is the one actually calling `SequencePacker` (the "equivalent" for `slack_pack_repair` would be its internal oracle), we profile `repair_regret_2_insertion` for candidate evaluations:
- **Internal candidate evaluations (SequencePacker calls):** 349
- **Geometry/feasibility checks:** 22,303
- **SequencePacker/pack calls:** 349
- **Wall-clock spent:** 4.423s (total over the 5 invocations)

*(Note: `alns_slack_pack_repair` spent **32.350s** executing its standalone logic without calling `SequencePacker`, making it the true hidden bottleneck of the repair phase).*

**Q1c. Operator Invocation Histogram (60s run)**
| Operator Name | Call Count |
| :--- | :--- |
| `repair_greedy_insertion` | 4 |
| `repair_regret_2_insertion` | 5 |
| `alns_slack_pack_repair` | 5 |

---

## INVESTIGATION Q2: SequencePacker Internal Cost Breakdown

**Q2b. Cumulative Phase Timers (60s run, across 14 ALNS iterations + repair ops)**
- **t_geometry_setup:** 0.028s
- **t_placement_loop:** 13.847s
- **t_feasibility_checks:** 13.052s *(Note: This is the dominant subset of t_placement_loop)*
- **t_objective_calc:** 0.019s
- **t_other:** 0.019s

**Q2c. Average Per-Block Placement Cost**
- **Total blocks placed:** 4,219
- **Estimated placement cost per block:** `13.847s / 4219` = **0.00328s** per block.

---

## INVESTIGATION Q3: R1 6-Tuple Contract Verification

**Q3a. 6-Tuple Contract Audit**
- **3-Tuples received:** 3,488
- **6-Tuples received:** 731
- **6-Tuples overridden:** 0

**Q3b. Contract Status**
**ACTIVE AND HONORED.** The 6-tuple contract is successfully triggered on Tier C, and the hard commitments are perfectly honored with an override rate of 0.

---

## INVESTIGATION Q4: Sanity — v26_baseline Reconciliation

**Q4a. Architectural Deltas (ogc2026/baseline vs v26_baseline)**
- **`myalgorithm.py`:** The `ogc2026/baseline` version removes the `ProcessPoolExecutor` parallel island model logic present in `v26_baseline`, reverting to single-threaded sequential execution.
- **`alns_optimizer.py`:** The `ogc2026/baseline` version introduces a UCB1 bandit framework (`alns_bandit.py`) and new slack-based operators (`alns_slack_pack_repair`, `alns_slack_shift_destroy`) that do not exist in `v26_baseline`.
- **`macro_fusion.py`:** The `ogc2026/baseline` version modifies `fuse_blocks` to stop zeroing out bay preferences for bays that cannot physically fit the block (leaving physical constraints purely to geometry checks), whereas `v26_baseline` rigidly zeroes them out.

**Q4b. Active Submission Target**
The **`ogc2026/baseline`** branch is the currently-active submission target. 
*Evidence:* All recent diagnostic directives and patches (Z1.5, Z1.7, Z1.8, Z1.9) have been exclusively executed in `ogc2026/baseline`. Furthermore, `ogc2026/baseline` contains newly introduced features like the UCB1 Bandit and slack operators that represent active development, whereas `v26_baseline` serves as an older/parallel reference point.
