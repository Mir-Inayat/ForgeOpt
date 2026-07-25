# Z1.19 Horizon-Bounding Sweep Results

## 1. Call-Site Audit
The `find_earliest_slot` method in `geometry_oracle.py` is invoked at the following locations:
- `alns_optimizer.py:727` (inside `_find_delayed_placement`)
- `micro_sa.py:21` (inside `try_insert`)
- `micro_sa.py:58` (inside `try_swap`)
- `hybrid_engine.py:247` (inside `_swap_macro_blocks`)
- `hybrid_engine.py:271` (inside `_insert_macro_block`)

Only `alns_optimizer.py:727` passes `due_date`. All other callers receive the unbounded behavior (since `due_date=None` by default). `_find_delayed_placement` gracefully skips candidates when `None` is returned, and if all candidates return `None`, the caller (`slack_pack_repair_core`) invokes the Z1.14 fallback path (`bay_id=0`, `x=0`, `y=0`, `entry_time=D-P`).

## 2. Sweep Results Table

| Instance | final_obj | Z1 | Z2 | Z3 | n_horizon_scan_calls | n_horizon_returned_none | n_horizon_returned_slot | mean_returned_entry_minus_D | n_null_mutations | rng_first_val |
|---|---|---|---|---|---|---|---|---|---|---|
| prob_1 | 547110.0 | 18.0 | 96.0 | 114.0 | 8400 | 6883 | 1517 | -2.95 | 0 | 0.64 |
| prob_2 | 4010.0 | 0.0 | 176.0 | 15.0 | 13700 | 8212 | 5488 | -4.69 | 0 | 0.64 |
| prob_3 | 118594.0 | 2.0 | 346.0 | 412.0 | 14853 | 6777 | 8076 | -5.12 | 0 | 0.64 |
| prob_4 | 337522.0 | 14.0 | 1810.0 | 90.0 | 7587 | 5882 | 1705 | -3.72 | 0 | 0.64 |
| prob_5 | 133951.0 | 2.0 | 1493.0 | 610.0 | 2809 | 2166 | 643 | -6.21 | 0 | 0.64 |
| prob_12 | 505008.0 | 14.0 | 948.0 | 1440.0 | 0 | 0 | 0 | 0.00 | 0 | 0.64 |
| prob_17 | None (Inf) | None | None | None | 7172 | 5182 | 1990 | -1.20 | 0 | 0.64 |
| prob_18 | None (Inf) | None | None | None | 7622 | 7498 | 124 | -4.31 | 0 | 0.64 |
| prob_19 | 5944827.0 | 423.0 | 1000.0 | 10742.0 | 4822 | 3641 | 1181 | -4.96 | 0 | 0.64 |

## 3. Delta vs Baseline Table

| Instance | Baseline (Z1.7 / Z1.14) | final_obj | Delta_Obj | Delta_% |
|---|---|---|---|---|
| prob_1 (A) | 110745 | 547110.0 | +436365.0 | +394.03% |
| prob_2 (A) | 62192 | 4010.0 | -58182.0 | -93.55% |
| prob_3 (A) | 143394 | 118594.0 | -24800.0 | -17.30% |
| prob_4 (A) | 359440 | 337522.0 | -21918.0 | -6.10% |
| prob_5 (A) | 223675 | 133951.0 | -89724.0 | -40.11% |
| prob_12 (B) | 544208 | 505008.0 | -39200.0 | -7.20% |
| prob_17 (C) | 5064572 | None | None | NaN |
| prob_18 (C) | 3881062 | None | None | NaN |
| prob_19 (C) | 6386796 | 5944827.0 | -441969.0 | -6.92% |

## Summary
The bounded-horizon patch falsified `H_horizon` as the solution to `prob_1`'s regression. Restricting the horizon scan (`horizon_slack=0.5`) resulted in 82% of candidates returning `None` (6883 / 8400) on `prob_1`, and the regression worsened from +367% (Z1.16) to +394.03%. Furthermore, `prob_17` and `prob_18` became fully infeasible during the Greedy placement phase, generating invalid macro fusion states. `prob_12` successfully bypassed Slack-Pack as intended (0 scan calls).
