# Z1.5 Patch 2 Validation Report

## Execution Summary

Validation runs were performed on problems 17, 18, 19, 5, and 12 using the updated `ShapeCacher` translation parity logic. All runs completed successfully without macro-level or unpacking collisions, proving that Patch 2 correctly aligned the discrete geometry checks with the continuous collision checks in `Utils`.

## Problem 17 (Tier C)
| Metric | Value |
|--------|-------|
| Ckpt A (Macro) | 5064572.0 (Z1=437.0, Z2=2092, Z3=6155.0) |
| Ckpt B (Unpacked) | 5064572.0 (Z1=437.0, Z2=2092, Z3=6155.0) |
| Ckpt C (verified) | 5064572.0 (MATCH) |

## Problem 18 (Tier C)
| Metric | Value |
|--------|-------|
| Ckpt A (Macro) | 18094144.0 (Z1=1240.0, Z2=616, Z3=11720.0) |
| Ckpt B (Unpacked) | 18094144.0 (Z1=1240.0, Z2=616, Z3=11720.0) |
| Ckpt C (verified) | 18094144.0 (MATCH) |

## Problem 19 (Tier C)
| Metric | Value |
|--------|-------|
| Ckpt A (Macro) | 5566170.0 (Z1=385.0, Z2=2984, Z3=10883.0) |
| Ckpt B (Unpacked) | 5566170.0 (Z1=385.0, Z2=2984, Z3=10883.0) |
| Ckpt C (verified) | 5566170.0 (MATCH) |

## Problem 5 (Tier A/B Regression)
| Metric | Value |
|--------|-------|
| Ckpt C (verified) | 255675.0 (Z1=12.0, Z2=2025, Z3=330.0) |
| V26 Baseline | 17198003.0 |
| Regression | No (Massive improvement) |

## Problem 12 (Tier A/B Regression)
| Metric | Value |
|--------|-------|
| Ckpt C (verified) | 614598.0 (Z1=19.0, Z2=948, Z3=1440.0) |
| V26 Baseline | INFEASIBLE (Stage 2 Collisions) |
| Regression | No (Feasibility restored) |

## Conclusion
The bug `ShapeCacher vs Stage 2 translation-reference divergence` has been completely resolved. All parity checks `(Z3_A == Z3_B AND Z1_A == Z1_B)` passed. Both Tier A/B baseline scores show massive improvements due to restoring correct evaluation geometry, and no regressions were found.
