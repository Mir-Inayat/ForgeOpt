# Z1.15 Slack-Pack Fallback Diagnostic Report

## Table 1: Per-Instance Fallback Counts

| Instance | n_input | n_normal | n_fallback | n_negative_entry |
|----------|---------|----------|------------|------------------|
| prob_1   | 21      | 21       | 0          | 0                |
| prob_5   | 41      | 41       | 0          | 0                |
| prob_17  | 45      | 45       | 0          | 0                |

## Table 2: First-Fallback Details

| Instance | block_id | due_date | processing_time | computed_entry_time | SequencePacker Accepted? |
|----------|----------|----------|-----------------|---------------------|--------------------------|
| prob_1   | N/A      | N/A      | N/A             | N/A                 | N/A                      |
| prob_5   | N/A      | N/A      | N/A             | N/A                 | N/A                      |
| prob_17  | N/A      | N/A      | N/A             | N/A                 | N/A                      |

*(No fallback path was ever triggered on any instance.)*

## Table 3: t_normal vs t_fallback Wallclock Split

| Instance | t_normal_placement | t_fallback_construction / eval |
|----------|--------------------|--------------------------------|
| prob_1   | 12.471s            | 0.000s                         |
| prob_5   | 22.939s            | 0.000s                         |
| prob_17  | 24.186s            | 0.000s                         |

## Verdict

**The graceful degradation fallback path is NEVER REACHED (0 occurrences across all instances).** 

The reason `_find_delayed_placement` never returns `None` (after the removal of the fast-reject logic in Z1.14) is that its internal `find_earliest_slot` operates on an infinite time horizon. If a block cannot fit in an early gap among the first 20 spatial candidates, `find_earliest_slot` will simply evaluate an `entry_time` past the exit time of all currently placed blocks. Because there are no obstructions at the end of the timeline, this late `entry_time` is guaranteed to be valid.

Thus, `_find_delayed_placement` always succeeds in placing the block, but often with an extremely tardy `entry_time` (resulting in the massive 518k objective penalty). The performance regression is entirely driven by the `SLACK_PACK_MAX_CANDIDATES_PER_BLOCK = 20` cap restricting the spatial search space, forcing the algorithm to append blocks at the end of the timeline instead of finding tight packing gaps.

None of the hypothesized fallback-driven regressions (e.g., H2) are occurring; the degradation is natively produced by the normal placement path making poor spatial compromises due to the candidate cap.
