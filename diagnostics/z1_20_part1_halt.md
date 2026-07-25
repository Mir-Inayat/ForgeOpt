# Z1.20 Part 1 - Smoke Test Failure (HALT)

The Z1.19 rollback was successfully applied to `geometry_oracle.py` (Edit 1) and `alns_optimizer.py:727` (Edit 2), strictly conforming to the authorized scope. However, the Part 1 Smoke Test falsified (F1 trigger).

**Smoke Test Results:**
- `prob_1`: 518,019.0 (Delta: **+367.76%**) ❌ Out of ±5% tolerance
- `prob_17`: 5,064,572.0 (Delta: 0.00%) ✅ Passed
- `prob_18`: 18,094,144.0 (Delta: **+366.22%**) ❌ Out of ±5% tolerance

### Suspect Edit / Root Cause Analysis
The regression is NOT caused by the Z1.19 rollback (the rollback was cleanly executed and correctly restored Tier C feasibility for `prob_17`). 
Instead, the suspect code is the **Z1.16 Adaptive Candidate Cap** (`cap = _slack_pack_candidate_cap(n_blocks)`) which is still active in `alns_optimizer.py`. 
- For `prob_1` (Tier A, N=50), the cap evaluates to `None` (uncapped), which scores `518,019.0` (+367.76%). This is the exact identical score produced during the Z1.16 directive.
- For `prob_18` (Tier C, N=300 macro-fused to 150), the adaptive cap evaluates to `None` (since `n_blocks=150` falls into the Tier A bucket defined in Z1.16, effectively un-capping it), causing massive starvation/regression during macro-block evaluation compared to the hard `K=20` cap of Z1.14.

Since the directive strictly forbids modifying anything other than the two Z1.19 rollback sites, the Z1.16 adaptive cap remains in place, making the expected "Z1.14 baseline" impossible to achieve on these instances.

Execution is HALTED. Part 2 diagnostic has not been started. Awaiting architect direction.
