# ADR 001: Disruption Events & Blast Radius Architecture

## 1. Status
**Accepted**

## 2. Context & Problem Statement
In industrial shipyard operations, the environment is highly dynamic. Static schedules frequently become invalid due to real-world disruptions. When these occur, we must repair the schedule. Standard cold-start re-optimization is too slow (>60s) and causes excessive "churn" (moving blocks that were unaffected by the disruption, causing operational confusion). We need a structured way to define these disruptions and a fast, targeted replanning mechanism.

Following the project blueprint, we are adopting **Architecture C: Warm-Start Reactive ALNS**. To implement this, we must precisely define the data contracts (JSON Schemas) for disruption events and formally define the mathematical and logical boundaries of the "Blast Radius" to minimize churn.

## 3. Decision

### 3.1 Disruption Event JSON Schema
We categorize disruptions into four main types: Resource Outage, Dynamic Injection, Temporal Shift, and Spatial Throttling. The events will flow into our system via REST or WebSocket, adhering to the following JSON Schema:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "DisruptionEvent",
  "description": "A dynamic disruption event requiring schedule repair.",
  "type": "object",
  "discriminator": { "propertyName": "event_type" },
  "required": ["event_id", "event_type", "timestamp"],
  "properties": {
    "event_id": { "type": "string", "format": "uuid" },
    "timestamp": { "type": "number", "description": "Time the event was registered" }
  },
  "oneOf": [
    {
      "title": "ResourceOutage",
      "properties": {
        "event_type": { "const": "RESOURCE_OUTAGE" },
        "bay_id": { "type": "string" },
        "crane_id": { "type": "string" },
        "start_time": { "type": "number" },
        "end_time": { "type": "number", "description": "Null implies indefinite outage until further notice" },
        "speed_factor": { "type": "number", "minimum": 0, "maximum": 1, "description": "0.0 for full breakdown, e.g., 0.5 for degraded performance" }
      },
      "required": ["event_type", "bay_id", "crane_id", "start_time"]
    },
    {
      "title": "DynamicInjection",
      "properties": {
        "event_type": { "const": "DYNAMIC_INJECTION" },
        "block": { 
          "type": "object",
          "description": "Details of the rush block (dimensions, target time, etc.)",
          "properties": {
            "block_id": { "type": "string" },
            "width": { "type": "number" },
            "height": { "type": "number" },
            "release_time": { "type": "number" },
            "due_date": { "type": "number" }
          },
          "required": ["block_id", "width", "height", "release_time", "due_date"]
        }
      },
      "required": ["event_type", "block"]
    },
    {
      "title": "TemporalShift",
      "properties": {
        "event_type": { "const": "TEMPORAL_SHIFT" },
        "block_id": { "type": "string" },
        "new_release_time": { "type": "number" },
        "new_due_date": { "type": "number" }
      },
      "required": ["event_type", "block_id"]
    },
    {
      "title": "SpatialThrottling",
      "properties": {
        "event_type": { "const": "SPATIAL_THROTTLING" },
        "bay_id": { "type": "string" },
        "x_min": { "type": "number" },
        "y_min": { "type": "number" },
        "x_max": { "type": "number" },
        "y_max": { "type": "number" },
        "start_time": { "type": "number" },
        "end_time": { "type": "number" }
      },
      "required": ["event_type", "bay_id", "x_min", "y_min", "x_max", "y_max", "start_time", "end_time"]
    }
  ]
}
```

### 3.2 Blast Radius Logic
The **Blast Radius** $\mathcal{B}_{\text{affected}}$ is the subset of blocks in the current schedule $\mathcal{P}$ that must be rescheduled due to the disruption $D$. All other blocks form $\mathcal{B}_{\text{frozen}} = \mathcal{P} \setminus \mathcal{B}_{\text{affected}}$ and remain strictly locked in their current spatial-temporal coordinates $(x, y, t_{\text{start}}, t_{\text{end}})$.

**Calculation Algorithm:**
1. **Initial Seed Generation:**
   - If $D$ is a `RESOURCE_OUTAGE` (crane failure), identify all blocks assigned to that crane during the outage window $[t_1, t_2]$. Add to $\mathcal{B}_{\text{affected}}$.
   - If $D$ is a `DYNAMIC_INJECTION` (rush block), the new block $B_{\text{rush}}$ is the initial seed.
   - If $D$ is a `TEMPORAL_SHIFT` on $B_i$, add $B_i$ to $\mathcal{B}_{\text{affected}}$.
   - If $D$ is a `SPATIAL_THROTTLING` zone $Z$, identify any blocks geometrically intersecting $Z$ during $[t_1, t_2]$. Add to $\mathcal{B}_{\text{affected}}$.

2. **Constraint Propagation (Ripple Effect):**
   - For every block in $\mathcal{B}_{\text{affected}}$, compute its new tentative bounding constraints.
   - Perform a spatial-temporal intersection query against $\mathcal{B}_{\text{frozen}}$.
   - If a frozen block overlaps with the strictly necessary bounds of an affected block (e.g., the rush block *must* take space that is currently occupied), remove the overlapping block from $\mathcal{B}_{\text{frozen}}$ and add it to $\mathcal{B}_{\text{affected}}$.
   - Repeat this propagation step until no new overlaps are detected (transitive closure).

3. **Termination:**
   - Output $\mathcal{B}_{\text{affected}}$. The Warm-Start ALNS is then invoked. The search space is restricted entirely to repairing coordinates for $\mathcal{B}_{\text{affected}}$. Churn penalty $Z_{\text{churn}}$ is applied relative to the original coordinates of blocks within $\mathcal{B}_{\text{affected}}$ to further minimize displacement.

## 4. Consequences
- **Pros:** Directly achieves the <3s latency target by significantly pruning the solver's search space. Eliminates chaotic churn by mathematically guaranteeing that non-intersecting blocks will not move.
- **Cons:** Requires a highly efficient spatial-temporal intersection query engine (likely an R-tree or bounding volume hierarchy extended with a time dimension) inside `forgeopt-core` to rapidly calculate the transitive closure of the blast radius.

## 5. References
- ForgeOpt Phase 0: Research Brief & Execution Plan (Architecture C)
- ForgeOpt System Engineering & Architecture Blueprint (Section 3.1)
