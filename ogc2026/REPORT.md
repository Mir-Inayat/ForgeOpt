# Move 1c Report: Q-Floor Fallback v2

## P3 Rebaseline Results

| seed | legacy | 1b (τ=0.5) | 1c (τ=0.15, N=100) | Δ% vs legacy | fallback_triggered_iter | fallback_reset_count | final_Q_repair |
|---|---|---|---|---|---|---|---|
| 13 | 8,423,883 | N/A | 4,889,798 | **-41.9%** (WIN) | None | 0 | N/A |
| 29 | 4,305,880 | "Half-loss" | 10,330,937 | **+139.9%** (LOSS) | 198 | 0 | `[0.261, 0.029]` |
| 47 | 6,824,419 | +6.8% regr | 6,396,628 | **-6.2%** (WIN) | 228 | 0 | `[0.093, 0.036]` |

## Spot-Check Results (60s)
- **P4 (Seed 13)**: 1c scored 32.0M, `no_fallback` scored 27.7M (1c Regressed)
- **P5 (Seed 13)**: 1c scored 26.4M, `no_fallback` scored 26.6M (Equivalent)
- **P6 (Seed 13)**: 1c scored 90.8M, `no_fallback` scored 86.2M (1c Regressed)

## Analysis

**Move 1c Failed.**
1. **N=100 is effectively a permanent latch:** Because ALNS iterations on large problems take several seconds, `_fallback_countdown = 100` equates to hundreds of seconds of wall time. The countdown *never* reaches 0 before the 300s limit expires. As a result, `fallback_reset_count` is 0 across the board, and the "soft reset" mechanism never fires.
2. **Regression on P3 Seed 29:** Seed 29 still suffers Q-collapse, triggers the fallback at iteration 198, gets permanently latched to a static `[0.5, 0.5]` selection for the remainder of the run, and finishes with a terrible 10.33M score (140% regression vs legacy).
3. **Misfires on P4/P6 Spot Checks:** The 60s spot checks on P4 and P6 showed regression when fallback was enabled, suggesting that the 0.15 threshold is *still* misclassifying healthy EWMA decay as Q-collapse on large problems.

## Pending Flag Flip

The default flag flip in `main.py` has been DEFERRED as instructed. It is NOT prepared as a diff because the approach failed the validation criteria (P3 regression > 5% vs legacy).

## Recommendation

**REJECT Move 1c.** Do not authorize the flag flip.
The time-boxed iteration countdown (`N=100`) is fundamentally incompatible with an environment where ALNS iteration throughput varies drastically based on problem size (P1 vs P6). We must rethink this guardrail entirely (e.g. time-based rather than iteration-based) or abandon it.
