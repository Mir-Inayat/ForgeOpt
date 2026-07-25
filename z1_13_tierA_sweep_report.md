# Z1.13 Tier A Sweep & Diagnostic Report

## 1. Instance Results

### Step 1: prob_1 (Tier A)
| Metric | Value |
|---|---|
| **Ckpt-C total** | 518,019.0 |
| **Decomposition** | Z1: 17.0, Z2: 96, Z3: 114.0 |
| **ALNS Iterations Completed** | 10 (20 mutate calls) |
| **n_candidates_evaluated** | 0 |
| **n_candidates_accepted** | 0 |
| **n_bays_skipped_fastreject** | 410 |
| **n_null_mutations** | 10 |
| **iteration_success_rate** | 50.00% |
| **None-Source Breakdown** | Slack-Pack: 10 |

### Step 2: prob_2 (Tier A)
| Metric | Value |
|---|---|
| **Ckpt-C total** | 62,192.0 |
| **Decomposition** | Z1: 2.0, Z2: 176, Z3: 15.0 |
| **ALNS Iterations Completed** | 16 (21 mutate calls) |
| **n_candidates_evaluated** | 2,320 |
| **n_candidates_accepted** | 15 |
| **n_bays_skipped_fastreject** | 257 |
| **n_null_mutations** | 5 |
| **iteration_success_rate** | 76.19% |
| **None-Source Breakdown** | Slack-Pack: 5 |

### Step 3: prob_3 (Tier A)
| Metric | Value |
|---|---|
| **Ckpt-C total** | 168,088.0 |
| **Decomposition** | Z1: 4.0, Z2: 397, Z3: 383.0 |
| **ALNS Iterations Completed** | 23 (33 mutate calls) |
| **n_candidates_evaluated** | 480 |
| **n_candidates_accepted** | 3 |
| **n_bays_skipped_fastreject** | 650 |
| **n_null_mutations** | 10 |
| **iteration_success_rate** | 69.70% |
| **None-Source Breakdown** | Slack-Pack: 10 |

### Step 4: prob_4 (Tier A)
| Metric | Value |
|---|---|
| **Ckpt-C total** | 359,440.0 |
| **Decomposition** | Z1: 15.0, Z2: 1810, Z3: 90.0 |
| **ALNS Iterations Completed** | 12 (16 mutate calls) |
| **n_candidates_evaluated** | 0 |
| **n_candidates_accepted** | 0 |
| **n_bays_skipped_fastreject** | 124 |
| **n_null_mutations** | 4 |
| **iteration_success_rate** | 75.00% |
| **None-Source Breakdown** | Slack-Pack: 4 |

### Step 5: prob_5 (Tier A)
| Metric | Value |
|---|---|
| **Ckpt-C total** | 231,049.0 |
| **Decomposition** | Z1: 0.0, Z2: 7207, Z3: 1204.0 |
| **ALNS Iterations Completed** | 9 (12 mutate calls) |
| **n_candidates_evaluated** | 0 |
| **n_candidates_accepted** | 0 |
| **n_bays_skipped_fastreject** | 162 |
| **n_null_mutations** | 3 |
| **iteration_success_rate** | 75.00% |
| **None-Source Breakdown** | Slack-Pack: 3 |

---

## 2. Summary Aggregate Table vs Z1.7 Baseline

| Instance | Z1.7 Baseline | Current (Z1.12 Patch) | Absolute Delta | Percentage Delta |
|---|---|---|---|---|
| **prob_1** | 110,745 | 518,019 | +407,274 | +367.7% |
| **prob_2** | 62,192 | 62,192 | 0 | 0.0% |
| **prob_3** | 143,394 | 168,088 | +24,694 | +17.2% |
| **prob_4** | 359,440 | 359,440 | 0 | 0.0% |
| **prob_5** | 223,675 | 231,049 | +7,374 | +3.3% |

*(Note: Higher score indicates degraded solution quality.)*

---

## 3. None-Source Breakdown
For every `None` mutation encountered across the entire Tier A sweep (32 total), the source was **exclusively the Slack-Pack repair operator**. Neither Greedy nor Regret-2 returned `None`.

---

## 4. Anomalous Observations

**1. Iteration Success Rates are Pathologically Low**
Success rates range from 50% to 76%. This indicates that up to half of all computational effort expended generating a mutation is completely discarded because Slack-Pack repair fails to place the destroyed blocks and returns `None`.

**2. Near-Zero Candidate Evaluation (0 candidates evaluated on prob_1, prob_4, prob_5)**
`n_candidates_evaluated` was precisely `0` for prob_1, prob_4, and prob_5, yet `n_bays_skipped_fastreject` triggered hundreds of times. This proves that **100% of the bays were being discarded by the fast-reject logic** before a single candidate coordinate could even be generated. 

**3. The Mathematical Flaw in Fast-Reject (Root Cause)**
The fast-reject capacity check implemented in Z1.12 calculates:
`placed_area = sum(block_area for block in oracle.placed_blocks)`
and rejects if `placed_area / bay_area > 0.95`.
However, `oracle.placed_blocks` contains **every block assigned to that bay over the entire time horizon**. The sum of the 2D areas of blocks arriving sequentially over time easily exceeds the physical 2D area of the bay. Consequently, once a bay has processed enough blocks over time, the `> 0.95` threshold is permanently tripped. This completely disables Slack-Pack repair in instances with long time horizons (like Tier A), resulting in catastrophic quality regressions (e.g., +367.7% on prob_1).
