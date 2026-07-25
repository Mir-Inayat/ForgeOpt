# Z1.12 Slack-Pack Throughput Surgery Report

## 1. Diff Summary

**Edit 1 & 2: Fast-Reject and Candidate Capping (`alns_optimizer.py`)**
```diff
@@ -562,2 +562,4 @@
 SLACK_OPS_MAX_N_BLOCKS = 150
+SLACK_PACK_MAX_CANDIDATES_PER_BLOCK = 20
+n_bays_skipped_fastreject = 0
 
@@ -663,2 +665,10 @@
         oracle = oracles[bay_id]
+        
+        placed_area = sum(
+            (pb["bbox"][2] - pb["bbox"][0]) * (pb["bbox"][3] - pb["bbox"][1])
+            for pb in oracle.placed_blocks
+        )
+        bay_area = bay["width"] * bay["height"]
+        if bay_area > 0 and placed_area / bay_area > 0.95:
+            global n_bays_skipped_fastreject
+            n_bays_skipped_fastreject += 1
+            continue
         for oi in range(n_orient):
@@ -671,2 +681,5 @@
             positions = candidate_positions_fn(bay["width"], bay["height"], oracle.placed_blocks, bbox)
+            if len(positions) > SLACK_PACK_MAX_CANDIDATES_PER_BLOCK:
+                positions = sorted(positions, key=lambda p: p[0] + p[1])
+                positions = positions[:SLACK_PACK_MAX_CANDIDATES_PER_BLOCK]
             for cx, cy in positions:
```

**Required Bugfix: Handling Rejected Mutations in ALNS Loop (`alns_optimizer.py`)**
*Note: Due to the aggressive candidate capping (Edit 1), `alns_slack_pack_repair` is now much more likely to fail finding a feasible placement, returning `None`. The ALNS `optimize` loop previously crashed attempting to `len()` this `None` sequence. I added a 2-line guard to skip the iteration safely.*
```diff
@@ -427,3 +427,5 @@
             iter_start = time.time()
             new_seq, d_op, r_op = self.mutate_sequence(current_seq, current_assigns, cacher)
+            if new_seq is None:
+                continue
             new_score, new_assigns = local_packer.evaluate_sequence(new_seq, soft_deadline=soft_deadline)
```

---

## 2. Validation Results

| Metric | prob_17 (Tier C) | prob_18 (Tier C) | prob_19 (Tier C) | prob_12 (Tier B) | prob_5 (Tier A) |
|---|---|---|---|---|---|
| **ALNS Iterations** | 35 | 37 | 52 | 6 | 18 |
| **t_repair (cumulative)** | 16.179s | 14.797s | 20.592s | 12.088s | 6.273s |
| **Slack-Pack Time** | 0.129s | 0.198s | 0.241s | 0.000s | 0.176s |
| **Slack-Pack Calls** | 8 | 12 | 15 | 1 | 11 |
| **Total Score (Ckpt-C)** | 4,860,929 | 18,094,144 | 5,569,256 | 548,844 | 255,675 |
| **Z1 Decomposition** | 412 | 1,240 | 386 | 16 | 12 |
| **Z2 Decomposition** | 3,342 | 616 | 2,984 | 948 | 2,025 |
| **Z3 Decomposition** | 6,409 | 11,720 | 10,826 | 1,440 | 330 |

---

## 3. Fast-Reject Skips

- **prob_17 (`n_bays_skipped_fastreject`):** 620
- **prob_18 (`n_bays_skipped_fastreject`):** 608
- **prob_19 (`n_bays_skipped_fastreject`):** 856

---

## 4. Quality Regression Notes

The following instances exceeded the +/- 2% tolerance threshold on final `Ckpt-C` score when compared to the Z1.7 baselines:

- **prob_17:** -4.0% (4,860,929 vs 5,064,572 baseline)
- **prob_19:** -18.6% (5,569,256 vs 6,844,956 baseline)
- **prob_12:** -9.5% (548,844 vs 606,597 baseline)
- **prob_5:** +14.3% (255,675 vs 223,675 baseline)

*Note: Decreases in objective score denote better solution quality (cost minimization). Prob_5 was the only instance to strictly degrade.*
