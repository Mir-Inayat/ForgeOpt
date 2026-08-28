# ForgeOpt / ShipyardOS: System Engineering & Architecture Blueprint
**A Cloud-Native, Disruption-Aware Spatial-Temporal Block Optimization & Digital Twin Platform**

---

## 1. Executive Summary & Vision

### 1.1 From Competition Solver to Industrial Platform
The **OGC 2026 Shipyard Block Scheduling and Spatial Packing** engine solved a static, offline mathematical puzzle. In industrial shipbuilding and large-scale manufacturing yards, operations are never static:
- Cranes break down or experience speed degradation.
- Urgent express blocks arrive unannounced with tight delivery deadlines.
- Fabrication delays shift downstream task release dates.
- Yard bays undergo emergency maintenance or capacity throttling.

**ForgeOpt (ShipyardOS)** transforms our battle-tested hybrid solver into an **enterprise-grade, event-driven, cloud-native optimization and digital twin platform**. It balances global solution quality (tardiness, workload balance, preferences) against **plan stability (minimal disruption churn)** with sub-second to multi-second reactive replanning.

```
       ┌────────────────────────────────────────────────────────┐
       │                Industrial Operational Events           │
       │   (Crane Failures, Rush Blocks, Delays, Capacity Drops)│
       └───────────────────────────┬────────────────────────────┘
                                   │ Event Stream (WebSocket / REST)
                                   ▼
       ┌────────────────────────────────────────────────────────┐
       │         ForgeOpt Gateway & State Manager (FastAPI)      │
       │         - Event Ingestion & Yard State Store (Postgres)│
       │         - Plan Versioning & Blast-Radius Calculation   │
       └───────────────────────────┬────────────────────────────┘
                                   │ Async Task Dispatch
                                   ▼
       ┌────────────────────────────────────────────────────────┐
       │         Distributed Optimization Engine (Workers)       │
       │   ┌────────────────────────────────────────────────┐   │
       │   │  Tier 1: Fast Reactive Warm-Start Repair (<3s)  │   │
       │   │  Tier 2: Multi-Engine Tournament (Hybrid+CP-SAT)│   │
       │   │  Tier 3: Parallel Island ALNS (Multi-Core)     │   │
       │   └────────────────────────────────────────────────┘   │
       └───────────────────────────┬────────────────────────────┘
                                   │ Telemetry & State Updates
                     ┌─────────────┴─────────────┐
                     ▼                           ▼
       ┌───────────────────────────┐ ┌───────────────────────────┐
       │ Live Digital Twin UI      │ │ Observability & Metrics   │
       │ - Real-Time Yard Canvas   │ │ - Prometheus & Grafana    │
       │ - 2D/3D Time Scrubber     │ │ - Convergence Tracking    │
       │ - Disruption Injector     │ │ - Churn & Blast Radius    │
       └───────────────────────────┘ └───────────────────────────┘
```

---

## 2. Academic & Engineering Research Framing

### 2.1 The Core Research Question
> *"Can a disruption-aware, multi-objective warm-start ALNS generate and repair spatial-temporal block packing plans with significantly higher schedule stability and lower latency than cold-start static optimization policies under real-time industrial disturbances?"*

### 2.2 Objective Decomposition: Multi-Objective Trade-Offs

$$\min \quad \Phi = w_1 Z_1 + w_2 Z_2 + w_3 Z_3 + w_4 Z_{\text{churn}} + w_5 Z_{\text{frag}}$$

| Objective | Metric Name | Industrial Meaning |
| :--- | :--- | :--- |
| **$Z_1$** | **Total Due-Date Tardiness** | Penalty for late delivery of blocks and sub-assemblies. |
| **$Z_2$** | **Bay Workload Imbalance** | Maximum normalized workload divergence across bays. |
| **$Z_3$** | **Bay Preference Deviation** | Efficiency loss from placing blocks in non-preferred bays. |
| **$Z_{\text{churn}}$** | **Plan Instability / Churn** | Penalty for moving previously committed blocks during dynamic replanning ($L_1$ time displacement + bay relocation penalty). |
| **$Z_{\text{frag}}$** | **Spatial Fragmentation** | Measure of wasted, unusable gaps in the yard space. |

---

## 3. Software Requirements Specification (SRS)

### 3.1 Functional Requirements (FR)

- **FR-1: Yard Modeling & Digital Twin Core**
  - Model rectangular shipyard bays with dimensional limits ($W \times H$).
  - Model multi-layer irregular polygonal blocks with non-convex geometries and rotation orientations ($0^\circ, 90^\circ, 180^\circ, 270^\circ$).
  - Model spatial-temporal crane clearance, non-overlap, and entry/exit sweep corridors.

- **FR-2: Dynamic Disruption Simulation Engine**
  - **Type A (Resource Outage):** Crane breakdown or speed throttling in Bay $j$ from $[t_1, t_2]$.
  - **Type B (Dynamic Injection):** Urgent express block $B_{\text{rush}}$ injected at runtime with high priority and tight due date.
  - **Type C (Temporal Shift):** Fabrication delay extending release time $r_i \to r_i + \Delta t$ or pulling in due date $d_i \to d_i - \Delta t$.
  - **Type D (Spatial Throttling):** Bay maintenance closing a rectangular sub-region $(x_1, y_1, x_2, y_2)$ during time window $[t_{\text{start}}, t_{\text{end}}]$.

- **FR-3: Reactive Warm-Start Replanner**
  - Calculate the **Blast Radius** of a disruption: Identify only the subset of blocks $\mathcal{B}_{\text{affected}}$ that directly collide with the disrupted resource or interval.
  - Freeze unaffected committed blocks ($\mathcal{B}_{\text{frozen}}$) to eliminate operational churn.
  - Execute localized destroy/repair on $\mathcal{B}_{\text{affected}}$ with a strict sub-3-second deadline for real-time operational continuity.

- **FR-4: Asynchronous Optimization Service & API Gateway**
  - Expose RESTful endpoints for scenario creation, instance uploading, plan querying, and disruption triggering.
  - Expose WebSocket channels for live streaming of solver convergence curves, operator statistics, and live block layout coordinates.
  - Multi-tenant background job execution with cancellation and priority preemption.

- **FR-5: Interactive Digital Twin Visualizer**
  - Modern, responsive web interface showing interactive 2D/3D shipyard yard layouts.
  - Interactive **Time Scrubber** ($t=0 \to t=T_{\max}$) with playback controls displaying dynamic entry, placement, and exit of blocks.
  - Interactive **Disruption Injector Toolbar**: click-and-drag to disable yard zones, drop rush orders, or trigger crane failures in real time.
  - Real-time side-by-side **Plan Diff Visualizer**: visually highlights what moved vs what stayed stable before and after a disruption.

---

### 3.2 Non-Functional Requirements (NFR)

- **NFR-1: Feasibility Guarantee (Stage 5 Compliance)**
  - Every exported or visualized plan must pass 100% strict geometric and temporal validity checks via the authoritative validation oracle. Zero tolerance for spatial overlaps or crane collisions.
- **NFR-2: Strict Monotonic Time Budgets**
  - Reactive repair must respond within $\le 3.0\text{s}$. Global multi-engine tournament must strictly adhere to the passed budget (e.g. 60s, 120s, 300s) with zero timeout violations.
- **NFR-3: Scalability & Concurrency**
  - Support handling instances up to $N = 500$ blocks and multi-bay layouts using parallel worker processes without memory leaks or process crashes.
- **NFR-4: Observability & Auditability**
  - Full telemetry: Prometheus metrics for iteration throughput, acceptance ratios, objective progression, and plan churn. Structured JSON logging of every disruption event and repair audit trail.

---

## 4. System Architecture & Component Design (ADD)

### 4.1 Architecture Stack

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          PRESENTATION LAYER (UI)                            │
│  - Modern Vanilla CSS & HTML5 Canvas / WebGL Interactive Digital Twin       │
│  - Real-Time Time-Scrubber (t=0..T) & Gantt Crane Trajectory Views          │
│  - Disruption Simulator Console & Real-Time Plan Diff Heatmaps              │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ HTTP / WebSockets
┌──────────────────────────────────────▼──────────────────────────────────────┐
│                         APPLICATION / API GATEWAY                           │
│  - FastAPI REST Gateway (Async request handling, OpenAPI docs)              │
│  - WebSocket Streamer (Live telemetry, solver progress, live yard state)    │
│  - Disruption Manager & Blast Radius Calculator                             │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ Redis Message Broker / Queue
┌──────────────────────────────────────▼──────────────────────────────────────┐
│                      DISTRIBUTED OPTIMIZER SERVICE                          │
│  - Worker Pool (ProcessPool / Celery Workers across CPU Cores)              │
│  - Warm-Start Reactive ALNS (Sub-3s Perturbation-Resistant Repair)          │
│  - Multi-Engine Tournament (Hybrid Micro-SA + CP-SAT Master Scheduler)      │
│  - Parallel Island ALNS (Dynamic Cooling SA + UCB1 Bandit Operators)        │
│  - Authoritative Validation Oracle (100% Stage 5 Feasibility Guard)         │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ Persistence & State
┌──────────────────────────────────────▼──────────────────────────────────────┐
│                            DATA & STORAGE LAYER                             │
│  - PostgreSQL / SQLite (Instances, Yard Layouts, Plan Versions, Audit Diffs)│
│  - File Artifact Store (JSON Solutions, Benchmark Matrices, Reports)        │
│  - Prometheus / OpenTelemetry (Metrics & Convergence Telemetry)              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Step-by-Step SDLC Implementation Roadmap

To avoid haphazard coding and build a truly flagship-grade major project, we follow an iterative, milestone-driven Software Development Life Cycle:

```
 Milestone 1 ──► Milestone 2 ──► Milestone 3 ──► Milestone 4 ──► Milestone 5
┌───────────┐   ┌───────────┐   ┌───────────┐   ┌───────────┐   ┌───────────┐
│Disruption │   │Warm-Start │   │Backend API│   │Digital    │   │Empirical  │
│Modeling & │   │Reactive   │   │& Service  │   │Twin Web   │   │Validation │
│Schemas    │   │ALNS Engine│   │Gateway    │   │Visualizer │   │& Report   │
└───────────┘   └───────────┘   └───────────┘   └───────────┘   └───────────┘
```

### Phase 1: Disruption Modeling & Data Contract Definition
- Define standardized JSON schemas for:
  - `DisruptionEvent`: Event type, affected bay/time/block, magnitude.
  - `PlanState`: Complete spatial-temporal coordinate allocation of all blocks.
  - `PlanDiff`: Added, removed, displaced, and delayed operations.
- Formulate the mathematical stability metric $Z_{\text{churn}}$.

### Phase 2: Warm-Start Reactive Replanner (`forgeopt-core`)
- Implement `BlastRadiusCalculator`: given a disruption event and current plan, identify locked blocks vs violated blocks.
- Implement `WarmStartALNS`: initialize search from the current incumbent, applying localized destroy operators on the violation neighborhood while applying penalties to moving committed blocks.
- Verify sub-3-second reactive replanning on benchmark instances.

### Phase 3: Cloud-Native API & Job Orchestrator (`forgeopt-server`)
- Build FastAPI service with asynchronous job queues (Redis / in-memory task runner).
- Implement REST endpoints for instance upload, plan generation, disruption triggering, and diff querying.
- Implement WebSocket streaming for real-time solver telemetry (objective curves, iteration counts, live coordinates).

### Phase 4: Digital Twin Interactive Web Interface (`forgeopt-ui`)
- Build a stunning, rich aesthetic web dashboard with:
  - 2D Canvas/WebGL Shipyard Yard Viewer showing colored blocks, crane movement corridors, and spatial clearance.
  - Time Scrubber slider allowing the user to scrub back and forth through time to watch blocks arrive, get packed, and exit.
  - Disruption Trigger Panel: interactive controls to disable cranes, inject rush blocks, or delay orders live.
  - Side-by-Side Diff View: visual heatmaps comparing Pre-Disruption vs Post-Disruption plans.

### Phase 5: Empirical Benchmark & Academic Validation Suite
- Create an automated benchmark comparing:
  1. *Cold Restart Policy* (re-running static solver from scratch upon disruption).
  2. *Naive Local Shift Policy* (pushing all subsequent blocks linearly in time).
  3. *ForgeOpt Warm-Start Reactive ALNS Policy*.
- Measure Pareto trade-offs: Recovery Latency, Tardiness, and Schedule Churn.
- Generate academic-grade publication figures (convergence plots, Pareto frontiers, disruption blast radius distributions).

---

## 6. Verification & Acceptance Criteria

| Component | Target Verification Metric | Acceptance Criteria |
| :--- | :--- | :--- |
| **Solver Feasibility** | Authoritative Validation Oracle | **100% Feasible (Stage 5)** across all generated and repaired plans. |
| **Reactive Speed** | Wall-Clock Latency | **$\le 3.0\text{s}$** for local disruption repair ($N \le 200$). |
| **Plan Stability** | Churn Ratio ($Z_{\text{churn}}$) | $\ge 80\%$ of unaffected blocks remain at identical $(x, y, t)$ coordinates. |
| **API Throughput** | Endpoint Response & Streaming | $< 50\text{ms}$ REST latency, $\ge 30\text{fps}$ WebSocket coordinate streaming. |
| **UI Aesthetics** | Visual Excellence & Usability | Modern dark mode, zero placeholders, interactive time scrubbing, live event triggers. |
