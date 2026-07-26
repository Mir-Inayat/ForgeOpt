# Verified Measured Baseline — ef7b19c

## Provenance & Protocol
- **Source Snapshot:** Commit `ef7b19c29187e18066675dc5d1c2f0f7c73496b9`
- **Harness:** `tools/measure_baseline.py`
- **Protocol:** Each instance (`prob_1`, `prob_17`, `prob_18`) is run in an isolated child Python process with `seed=42` and `timelimit=60.0`.

## Baseline Definition Notice
- Historical Z1.14 scores (`110,745` and `3,881,062`) are unresolved historical claims and are **NOT acceptance gates**.
- This baseline is defined by commit `ef7b19c` plus this committed measurement harness and diagnostic output.
- Measured results are comparable ONLY when seed (42), passed limit (60.0s), input hashes, utility hash, and source SHA match.
