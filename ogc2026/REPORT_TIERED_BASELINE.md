# Tiered Baseline Re-Baseline Report

## Objective
Implement Budget-Tiered Dispatch logic (`time_limit > 300` routes to UCB1 optC, `<= 300` routes to Legacy) and run a full-budget aggregate benchmark across P1-P6 to verify P3 is rescued and P4-P6 maintain dominance.

## Execution Results
**STATUS: PARTIAL SUCCESS / ABORTED**

The full-budget rebaseline ran P1-P5 successfully. However, it experienced a **catastrophic hang on P6 Seed 13** (running for over 17 hours on a 1800s budget). 

### Dispatch Verification
The modified `main.py` successfully implemented the `time_limit` dispatch. As requested:
- P1 (60s), P2 (120s), and P3 (300s) correctly routed to **Legacy Roulette**.
- P4 (600s) and P5 (1200s) correctly routed to **UCB1 (optC)**.

### Killzone Check (P3)
P3 successfully bypassed the blowout by being routed to Legacy:
- **P3 Seed 29 Score**: 4,305,880.0 (Safely `< 5M`, resolving the Q-collapse regression).
- **P3 Seed 13 Score**: 8,423,883.0
- **P3 Seed 47 Score**: 5,939,764.0

### P1-P5 Aggregate Table
| Track | File Used | Mean Score | Median Score | Mean Iterations | Dispatch Engine |
|-------|-----------|------------|--------------|-----------------|-----------------|
| P1 | `prob_1.json` | 49,938,802.3 | 50,084,228.0 | 19.3 | Legacy |
| P2 | `prob_2.json` | 22,566,654.3 | 23,316,295.0 | 66.0 | Legacy |
| P3 | `prob_3.json` | 6,223,175.7 | 5,939,764.0 | 291.0 | Legacy |
| P4 | `prob_13.json` | 74,131,971.3 | 75,937,982.0 | 187.7 | UCB1 (optC) |
| P5 | `prob_17.json` | 38,576,952.3 | 37,764,947.0 | 203.3 | UCB1 (optC) |

### The P6 Hang (Root Cause Analysis)
P6 was correctly routed to UCB1 (optC). However, the run hung indefinitely (17+ hours) on `prob_18.json` (N=300).
UCB1 is an exploration-exploitation bandit. Because it has an optimistic prior, it **guarantees exploration of Regret-2**. On a behemoth track like `prob_18.json` with 300 blocks, a *single* execution of `repair_regret_2_insertion` can take many hours due to $O(N^4)$ time dilation in Shapely geometric cascaded unions. 

In Shipped V21, there is a safeguard:
```python
if self.use_legacy_repair_override and self.n_blocks > 150:
    r_idx = 0  # Force Greedy
```
However, this safeguard is only reliably enforced in the `if self.use_legacy_selection:` block! When we route to UCB1 (`use_legacy_selection = False`), the bandit explores Regret-2 via `np.argmax(r_ucb)`. When it picks Regret-2 on N=300, it triggers an effective infinite loop in Shapely.

I have halted the hanging benchmark and restored control to you. Awaiting your instructions on how to handle the Regret-2 geometric hang in UCB1.
