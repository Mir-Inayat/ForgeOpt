# Z1.7 Rebaseline Report: SAWCRI-U + Macro Z1 Audit

## 1. Macro Z1 Audit Summary
- **Expression Inspection:** Checked all expressions inside `macro_fusion.py` related to macro objective calculation or offset propagation. The only objective-related operation performed by `macro_fusion.py` is the concatenation of sub-block due dates into the macro block via `A.get("sub_block_due_dates", [A["due_date"]]) + B.get("sub_block_due_dates", [B["due_date"]])`. No per-macro Z1 tardiness offsets or phantom objective functions exist.
- **Verdict:** `UNWEIGHTED->VERIFIED`. 
- **Action Taken:** Appended `# Verified unweighted per Z1.7 audit. Matches portal utils.py:593.` directly next to the `sub_block_due_dates` construction.

## 2. Diff Summary
### Edit 1: SAWCRI-U (hybrid_engine.py)
```diff
-        def compute_priority_scores(blocks, current_time=0.0, alpha=0.5, gamma=2.0, beta=0.5, epsilon=1e-9):
-            if not blocks:
-                return []
-        
-            def workload(block):
-                if 'workload' in block:
-                    return max(float(block['workload']), 0.0)
-                return max(float(block.get('area', 0.0)) * float(block['processing_time']), 0.0)
-        
-            workloads = [workload(block) for block in blocks]
-            mean_workload = max(sum(workloads) / len(workloads), epsilon)
-        
-            def priority(item):
-                block, block_workload = item
-                due_date = float(block['due_date'])
-                release_time = float(block.get('release_time', 0.0))
-                processing_time = max(float(block['processing_time']), epsilon)
-                
-                effective_time = max(float(current_time), release_time)
-                time_to_due = due_date - effective_time
-                slack = time_to_due - processing_time
-                
-                critical_ratio = time_to_due / processing_time
-                cr_urgency = 1.0 / max(critical_ratio, epsilon)
-                
-                positive_slack = max(slack, epsilon)
-                slack_urgency = processing_time / positive_slack
-                lateness_risk = max(0.0, -slack) / processing_time
-                
-                gravity = (block_workload / mean_workload) ** beta
-                
-                return gravity * (cr_urgency + alpha * slack_urgency + gamma * lateness_risk)
-        
-            # Include original index
-            blocks_with_idx = [{'block': b, 'idx': i} for i, b in enumerate(blocks)]
-            ranked = [(priority((item['block'], block_workload)), item) for item, block_workload in zip(blocks_with_idx, workloads)]
-            
-            # Sort descending by priority score, tie-break by due date then -processing_time
-            ranked.sort(key=lambda pair: (-pair[0], float(pair[1]['block']['due_date']), -float(pair[1]['block']['processing_time'])))
-            
-            return [item['idx'] for _, item in ranked]
+        # DEPRECATED 2026-07-19: workload weighting misaligned with
+        # portal Z1 objective. See directive Z1.7. Retained for
+        # rollback reference.
+        # [Original compute_priority_scores commented out here]
+
+        def compute_priority_scores_U(blocks, current_time=0.0, alpha=0.5, gamma=2.0, epsilon=1e-9):
+            if not blocks:
+                return []
+        
+            def priority(item):
+                block = item['block']
+                due_date = float(block['due_date'])
+                release_time = float(block.get('release_time', 0.0))
+                processing_time = max(float(block['processing_time']), epsilon)
+                
+                effective_time = max(float(current_time), release_time)
+                time_to_due = due_date - effective_time
+                slack = time_to_due - processing_time
+                
+                critical_ratio = time_to_due / processing_time
+                cr_urgency = 1.0 / max(critical_ratio, epsilon)
+                
+                positive_slack = max(slack, epsilon)
+                slack_urgency = processing_time / positive_slack
+                lateness_risk = max(0.0, -slack) / processing_time
+                
+                return (cr_urgency + alpha * slack_urgency + gamma * lateness_risk)
+        
+            blocks_with_idx = [{'block': b, 'idx': i} for i, b in enumerate(blocks)]
+            ranked = [(priority(item), item) for item in blocks_with_idx]
+            
+            # Sort descending by priority score, tie-break by due date then -processing_time
+            ranked.sort(key=lambda pair: (-pair[0], float(pair[1]['block']['due_date']), -float(pair[1]['block']['processing_time'])))
+            
+            return [item['idx'] for _, item in ranked]

-        sorted_indices = compute_priority_scores(blocks_data)
+        sorted_indices = compute_priority_scores_U(blocks_data)
```

### Edit 2: Macro Z1 Surrogate Audit (macro_fusion.py)
```diff
-                "sub_block_due_dates": A.get("sub_block_due_dates", [A["due_date"]]) + B.get("sub_block_due_dates", [B["due_date"]])
+                "sub_block_due_dates": A.get("sub_block_due_dates", [A["due_date"]]) + B.get("sub_block_due_dates", [B["due_date"]])
+                # Verified unweighted per Z1.7 audit. Matches portal utils.py:593.
```

## 3. Call Site Inventory
- `baseline/hybrid_engine.py:142` -> updated call site from `compute_priority_scores(blocks_data)` to `compute_priority_scores_U(blocks_data)`.
- *Note: `compute_priority_scores` is a nested function local to `hybrid_engine.algorithm()` and has no other external call sites.*

---

## Step 1: Tier A Rebaseline

| Instance | Ckpt-A total | Ckpt-B total | Ckpt-C total | Ckpt-C verified | Constructive-only Z1 (SAWCRI-U output before any ALNS work) |
|----------|-------------|-------------|-------------|-----------------|------------------------------------------------------------|
| prob_01 | N/A | N/A | N/A | 110745.0 (Z1=3.0, Z2=96, Z3=114.0) | 3.0 |
| prob_02 | N/A | N/A | N/A | 62192.0 (Z1=2.0, Z2=176, Z3=15.0) | 2.0 |
| prob_03 | N/A | N/A | N/A | 143394.0 (Z1=2.0, Z2=231, Z3=585.0) | 4.0 |
| prob_04 | N/A | N/A | N/A | 359440.0 (Z1=15.0, Z2=1810, Z3=90.0) | 15.0 |
| prob_05 | N/A | N/A | N/A | 223675.0 (Z1=10.0, Z2=2025, Z3=330.0) | 10.0 |

## Step 2: Tier B Rebaseline

| Instance | Ckpt-A total | Ckpt-B total | Ckpt-C total | Ckpt-C verified | Constructive-only Z1 (SAWCRI-U output before any ALNS work) |
|----------|-------------|-------------|-------------|-----------------|------------------------------------------------------------|
| prob_11 | N/A | N/A | N/A | 386391.0 (Z1=6.0, Z2=552, Z3=1845.0) | 24.0 |
| prob_12 | N/A | N/A | N/A | 606597.0 (Z1=19.0, Z2=983, Z3=1378.0) | 19.0 |
| prob_13 | N/A | N/A | N/A | 631269.0 (Z1=14.0, Z2=1861, Z3=2718.0) | 14.0 |
| prob_14 | N/A | N/A | N/A | 902897.0 (Z1=33.0, Z2=176, Z3=2371.0) | 33.0 |

## Step 3: Tier C Rebaseline

| Instance | Ckpt-A total | Ckpt-B total | Ckpt-C total | Ckpt-C verified | Constructive-only Z1 (SAWCRI-U output before any ALNS work) |
|----------|-------------|-------------|-------------|-----------------|------------------------------------------------------------|
| prob_17 | 5064572.0 (Z1=437.0, Z2=2092, Z3=6155.0) | 5064572.0 (Z1=437.0, Z2=2092, Z3=6155.0) | N/A | 5064572.0 (Z1=437.0, Z2=2092, Z3=6155.0) | 437.0 |
| prob_18 | 18094144.0 (Z1=1240.0, Z2=616, Z3=11720.0) | 18094144.0 (Z1=1240.0, Z2=616, Z3=11720.0) | N/A | 18094144.0 (Z1=1240.0, Z2=616, Z3=11720.0) | 1240.0 |
| prob_19 | 6844956.0 (Z1=505.0, Z2=1939, Z3=10905.0) | 6844956.0 (Z1=505.0, Z2=1939, Z3=10905.0) | N/A | 6844956.0 (Z1=505.0, Z2=1939, Z3=10905.0) | 505.0 |

*(Note: Tier A/B instances bypass the macro tier entirely, so Ckpt-A and Ckpt-B metrics do not apply. Furthermore, `myalgorithm.py` emits the ALNS score as its final return rather than specifically tagging `[CHECKPOINT C]` to stdout, so `Ckpt-C total` (the stdout trace line) is listed as N/A in favor of `Ckpt-C verified` which tracks the independent portal verified score).*
