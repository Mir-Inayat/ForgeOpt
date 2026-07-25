# Z1.8 Diagnostic Report

## INVESTIGATION Q1: Ckpt A Definition Consistency

**Q1a. run_rebaseline.py Ckpt A Capture Point**
```python
def parse_checkpoints(out_text):
    ckpt_a = "N/A"
    ckpt_b = "N/A"
    for line in out_text.split('\n'):
        if "[CHECKPOINT A] Macro Score:" in line:
            # e.g. [CHECKPOINT A] Macro Score: 5064572.0 (Z1=437.0, Z2=2092, Z3=6155.0)
            ckpt_a = line.split("Macro Score:")[1].strip()
        if "[CHECKPOINT B] Unpacked Score:" in line:
            ckpt_b = line.split("Unpacked Score:")[1].strip()
    return ckpt_a, ckpt_b
```
**Identification:** This captures the solution **AFTER** ALNS runs. The `[CHECKPOINT A]` line is printed inside `myalgorithm.py` only after `ALNSOptimizer` completes its search and returns `best_assigns`, which is then packed into `macro_sol`.

**Q1b. run_patch1_val.py Ckpt A Capture Point**
```python
    def hooked_hybrid(prob_info, timelimit):
        nonlocal ckpt_a
        sol = orig_hybrid(prob_info, timelimit)
        if sol is not None:
            feas = myalgorithm.shadow_evaluate_macro(prob_info, sol)
            ckpt_a = feas
        return sol
```

**Q1c. Semantic Equivalence**
**NO.** 
Difference: The Patch 1 harness evaluates the initial constructive seed *before* it is handed to ALNS, whereas the Z1.7 rebaseline parser evaluates the final optimized result *after* ALNS finishes.

---

## INVESTIGATION Q2: Tier C ALNS Activity

**Q2b. Instrumentation Results (prob_17, 60s)**
```
Total iterations completed within budget: 7
Total accepted moves: 0
Total improving moves (delta < 0 on portal-weighted objective): 0
Best-solution updates: 0
```

**Q2c. Classification**
**STARVED** (very few iterations completed).

---

## INVESTIGATION Q3: prob_19 Total Score Regression

**Q3a. RNG Seed Identifiers**
- **RNG seed used for Z1.7 prob_19 run:** Implicit (System Time) — `run_rebaseline.py` did not explicitly invoke `random.seed()`.
- **RNG seed used for Patch 2 prob_19 run:** Implicit (System Time) — `run_patch2_val.py` did not explicitly invoke `random.seed()`.

**Q3b. Re-run**
Since the seeds were identical only in their non-determinism (relying on different system times), the regression cannot be determined to be deterministic from a single sample. Therefore, `prob_19` was **NOT** re-run.
