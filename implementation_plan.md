# SOTA Transformation Plan: OGC 2026 (3D Spatial Scheduling)

I have analyzed your current codebase in `Desktop/HardestChallenge`. You are currently using a **Two-Phase Decoupled Architecture**:
1. **Phase 1 (Temporal):** Google OR-Tools (CP-SAT) schedules blocks and assigns them to bays using a "1D Area Cumulative Constraint" (`bay_areas[j] * safety_factor`).
2. **Phase 2 (Spatial):** A Greedy "Bottom-Left Gravity Slide" heuristic tries to pack the blocks based on the CP solver's sequence.

## The Flaw in the Current Baseline (Local Optimum Trap)
Your CP solver is completely **blind to geometry**. It assumes that if a bay has $1000m^2$ of space, and 3 irregular blocks each take up $300m^2$, they will fit. But because they are irregular polygons, they might interlock terribly and require $1200m^2$ of bounding box space! 
Because the CP solver makes decisions based on bad geometric assumptions, your Phase 2 geometric packer is forced into terrible corners, exactly like the "Greedy Trap" we saw in the drone routing.

---

## The State-of-the-Art (SOTA) Alternatives
To shatter this ceiling, we need an architecture where the Spatial and Temporal dimensions are coupled, or where we use Metaheuristics to rapidly explore and repair sequences. Here are the 3 SOTA approaches for the "Irregular Block Spatial Scheduling Problem":

### Option 1: Adaptive Large Neighborhood Search (ALNS) + No-Fit Polygons (NFP)
*The Metaheuristic SOTA*
- **How it works:** Similar to our drone engine! We abandon the slow CP-Solver. We generate a fast initial schedule, then rapidly "Destroy" the schedule (e.g., rip out the 10 worst-placed blocks) and "Repair" it. 
- **The Geometry:** Instead of a slow grid search or "gravity slide", we use mathematical **No-Fit Polygons (NFP)** to calculate the exact continuous coordinates where irregular blocks perfectly interlock. 
- **Pros:** Blisteringly fast iterations. Constantly escapes local optima.
- **Cons:** Implementing NFP for layered polygons in Python is mathematically difficult.

### Option 2: Sequence-Based Genetic Algorithm (GA) + Bottom-Left-Fill (BLF)
*The Evolutionary SOTA*
- **How it works:** Instead of solving for time, we just solve for *sequence*. A Genetic Algorithm breeds thousands of arrays (e.g., `[Block 4, Block 1, Block 9...]`). 
- **The Geometry:** For each sequence, a determinisic "Bottom-Left-Fill" algorithm packs them into the bay as tightly as possible, letting the physical geometric simulation organically dictate the start and exit times.
- **Pros:** Never creates geometrically impossible schedules. Very robust.
- **Cons:** Slower to evaluate than ALNS; requires heavy JIT compiling to run thousands of generations.

### Option 3: Deep Reinforcement Learning (Tetris-Agent)
*The Emerging ML SOTA*
- **How it works:** We treat the bay like a game of 3D Tetris. We train a Neural Network (using PPO) to look at the "Grid Rasterization" of the bay and predict the best `(X, Y, Orientation)` for the next block. 
- **Pros:** Inference takes milliseconds once trained. Can recognize complex interlocking patterns that math heuristics miss.
- **Cons:** Requires a massive training pipeline and thousands of simulated episodes.

---

## User Review Required
Which SOTA paradigm excites you the most? 
1. Do you want to build another **ALNS / Simulated Annealing** engine like we did for the drones?
2. Do you want to pivot to a **Genetic Algorithm**?
3. Or stick to **OR-Tools (CP)** but drastically improve the "Geometry Oracle" to feed it exact placement graphs?
