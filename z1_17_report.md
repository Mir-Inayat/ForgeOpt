=== Z1.17 DIAGNOSTIC REPORT ===

--- TASK 1: prob_17 fault trace ---
Exception type: None
Exception message: N/A (prob_17 became FEASIBLE)
Iteration at fault: N/A
Block ID at fault: N/A
Tier: C
K in effect: 20
n_cand_pre_cap: N/A
n_cand_post_cap: N/A
Traceback (last 5 frames):
(None)

*HALT CONDITION TRIGGERED: prob_17 became FEASIBLE (Ckpt-C = 4819030.0) with only instrumentation added, indicating the Z1.16 fault was a timing/order-dependent anomaly or RNG divergence.*

--- TASK 2: prob_1 horizon telemetry ---
Total slack-pack invocations: 8600
Tardiness horizon (max_entry - due_date), across all calls:
  min:  0.000
  max:  50.000
  mean: 14.620
  p50:  11.000
  p95:  42.000
n_calls with max_entry > due_date: 6379
n_calls with min_entry > due_date: 6379   (i.e. ALL K candidates tardy)
Mean process_duration of placed blocks: 7.302
Mean due_date of placed blocks: 32.674

--- TASK 3: prob_12 tier/cap wiring ---
Total slack-pack invocations: 0
Tier detected: N/A
K_effective histogram: {}
n_candidates_generated (pre-cap) histogram: {}
n_TIER-BUG events: 0
n_CAP-BUG events: 0

*Note for Task 3: The cap wiring is fully bypassed on Tier B because `alns_slack_pack_repair` begins with `if state.n_blocks > SLACK_OPS_MAX_N_BLOCKS:` (which is 150), forcing prob_12 (N=200) to short-circuit into `repair_greedy_insertion`. Slack-Pack is never executed for prob_12.*

=== END Z1.17 DIAGNOSTIC REPORT ===
