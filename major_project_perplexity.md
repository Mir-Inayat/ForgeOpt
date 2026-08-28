<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# I need to decide something really good for major project

For a CS major project, choose something that is **research-backed, deployable, measurable, and aligned with the job role you want next**—not just a generic CRUD or chatbot app. A strong topic is original enough to stand out, relevant to a real problem, and realistically manageable within your timeline. [^1_1]

Given your background in AI/ML, fintech compliance, computer vision, and systems work, my strongest recommendation is:

## Best Project Direction

### **AI-Powered Financial Fraud \& Compliance Investigation Platform**

Build a platform that ingests transaction data, invoices, policies, and supporting documents, then:

- Detects suspicious transactions using anomaly detection and graph-based risk scoring
- Extracts data from invoices and documents using OCR + vision-language models
- Links entities such as vendors, accounts, directors, invoices, and transactions in a knowledge graph
- Uses an LLM agent to generate an **auditable investigation report** with evidence citations
- Provides a dashboard for investigators to review alerts, override decisions, and give feedback
- Adds explainability: “This transaction was flagged because of unusual amount, rapid fund movement, related-party link, and invoice mismatch”

This extends your existing compliance/audit work but makes it substantially more technically rigorous and major-project-worthy.

## Why It Fits You

| Dimension | Why this works |
| :-- | :-- |
| Resume value | Demonstrates AI/ML, backend systems, data engineering, explainability, and full-stack product thinking |
| Research potential | You can evaluate anomaly detection, graph learning, retrieval quality, and LLM-grounded report accuracy |
| Real-world relevance | Fraud detection, AML, audit automation, invoice fraud, and compliance are genuine enterprise problems |
| Demo strength | A dashboard with synthetic suspicious cases makes for a compelling faculty and recruiter demonstration |
| Continuity | Builds on your AuditIQ and multi-agent financial-compliance experience rather than starting from zero |

Projects are strongest when they solve a meaningful problem, deliberately develop new skills, and can be completed through visible milestones rather than remaining an oversized idea. [^1_2][^1_3]

## Technical Architecture

- **Frontend:** Next.js/React + Tailwind + charts and graph visualization
- **Backend:** FastAPI or Node.js, PostgreSQL, Redis, Docker
- **Data processing:** Python, Pandas, Apache Airflow or a lightweight job queue
- **ML layer:** Isolation Forest/XGBoost baseline, graph features or GNN as an advanced extension
- **Document intelligence:** PaddleOCR/Docling plus layout-aware extraction
- **Graph:** Neo4j, or PostgreSQL with graph-oriented relationship tables
- **LLM/RAG:** Local or API model with structured outputs, evidence retrieval, guardrails, and citation enforcement
- **Observability:** MLflow for experiments; Prometheus/Grafana or OpenTelemetry for system traces


## Make It Academic, Not Just an App

Your core contribution should be a question you can test, for example:

> Does combining transaction anomaly detection, document inconsistency signals, and entity-graph features improve fraud-alert precision compared with transaction-only detection?

Evaluate with:

- Precision, recall, F1, PR-AUC for alert detection
- False-positive rate—critical in real compliance workflows
- Ablation study: transaction-only vs. transaction + document vs. transaction + document + graph
- LLM report grounding rate: percentage of report claims supported by retrieved evidence
- Latency and cost per investigation

Using explicit selection criteria and scoring candidate projects helps prevent choosing something impressive-sounding but infeasible; feasibility, relevance, scope, and expected value should all be evaluated. [^1_4][^1_5]

## Sensible Scope

**MVP, first 4–6 weeks**

- Synthetic transaction dataset and document corpus
- Rule-based + Isolation Forest alerting
- Basic dashboard and case queue
- Evidence-backed LLM case-summary report

**Strong final version**

- Graph-based entity links and risk propagation
- Invoice-to-transaction mismatch detection
- Human reviewer feedback loop
- RBAC, audit logs, Dockerized deployment
- Proper evaluation report and demo dataset

**Do not make the first version**

- Real-time banking integrations
- A fully autonomous agent allowed to close cases
- A giant multi-agent setup with no measurable advantage
- Claims of detecting fraud without a labeled or carefully simulated evaluation dataset


## Two Excellent Alternatives

1. **Privacy-preserving medical image triage system**
Extend your YOLOv8 work with uncertainty estimation, active learning, federated-learning simulation, explainability, and clinician-facing review workflows. Great if you want an ML/CV-focused career.
2. **AI incident-response copilot for cloud logs**
Ingest logs, detect anomalies, build causal event timelines, retrieve runbooks, and propose—but do not automatically execute—remediation. Great for systems, cybersecurity, MLOps, and observability roles.

My pick remains the **financial fraud and compliance investigation platform**, because it combines your proven domain advantage with deep engineering and measurable ML research—exactly what differentiates a major project from a polished demo.
<span style="display:none">[^1_10][^1_6][^1_7][^1_8][^1_9]</span>

<div align="center">⁂</div>

[^1_1]: https://www.youtube.com/watch?v=C_cz1ttk6xI

[^1_2]: https://medium.com/@bestineokinda/how-to-choose-a-project-youll-actually-finish-and-be-proud-of-ef59001d32f6

[^1_3]: https://rebelsguidetopm.com/how-to-decide-what-projects-to-do/

[^1_4]: https://scottberkun.com/2013/how-to-make-project-decisions/

[^1_5]: https://www.tempo.io/blog/decision-making-in-project-management

[^1_6]: https://www.youtube.com/watch?v=6-yDdbEs5iY

[^1_7]: https://www.scotthyoung.com/blog/2016/02/18/choosing-projects/

[^1_8]: https://www.youtube.com/watch?v=if_z7pMA85g

[^1_9]: https://www.linkedin.com/pulse/how-choose-your-first-major-project-developer-soumik-singha-pqjhc

[^1_10]: https://www.facebook.com/groups/112771712229961/posts/2283208201852957/


---

# that's basic, be a ruthless mentor and criticize if anything is wrong...

I need something that top college students like people in harvard mit work on...
also mosst of the stuff in the project u suggested overlaps with what I have already done right...
I would see something in cloud, observability, big data applications, also I ecently worked alot on metaheuristics so maybe that...

You are right. My previous suggestion was **too incremental and too close to your existing compliance/audit portfolio**—good for a product extension, not strong enough as a flagship major project. A “dashboard + LLM + anomaly detector” is now common, and claiming agentic intelligence without a precise systems contribution is a red flag.

The project should have a sharp technical thesis, a real benchmark, a measurable trade-off, and a failure mode worth solving—not merely a stack of trendy components.

## The Project To Build

### **OptiTrace: Adaptive, SLO-Aware Observability Under a Telemetry Budget**

Build a cloud-native system that **decides what telemetry to collect, at what sampling rate, and where to place tracing instrumentation** across a Kubernetes microservice deployment—while staying within a fixed compute/network/storage budget and preserving incident-detection quality.

In plain English: modern systems generate too many logs, metrics, and traces to collect everything at full fidelity. Your system uses an online **Adaptive Large Neighborhood Search (ALNS)** or multi-objective metaheuristic to dynamically choose the best observability policy when workload and failure conditions change.

That is a legitimate systems-and-optimization project, rather than another monitoring dashboard. Distributed tracing is genuinely valuable for observing end-to-end request paths in microservices, while research also shows that single telemetry signals are insufficient for accurately characterizing performance anomalies. [^2_1][^2_2]

## What It Optimizes

Your decision vector can include:

- Which services should have tracing enabled
- Trace sampling rate per service, route, tenant, or request class
- Which logs to retain, aggregate, redact, or drop
- Metric collection frequency and cardinality limits
- Which traces deserve tail sampling because they are slow, error-prone, novel, or SLO-threatening
- Placement of eBPF/profiling agents if you want a deeper systems component
- Resource allocation for the telemetry pipeline: Kafka partitions, OpenTelemetry collectors, storage, and query capacity

The optimizer balances conflicting objectives:

$$
\text{maximize } \alpha(\text{incident detection quality}) + \beta(\text{root-cause fidelity}) - \gamma(\text{telemetry cost}) - \delta(\text{overhead})
$$

This is naturally multi-objective: higher tracing detail improves diagnosis but increases latency, storage, network use, and operational cost. Research on cloud environments identifies resource allocation and task scheduling as optimization problems where metaheuristics are relevant, while metaheuristics are especially appropriate when search spaces are complex and combinatorial. [^2_3][^2_4]

## Why This Is Actually Strong

| Criterion | OptiTrace |
| :-- | :-- |
| Novelty | Optimizes the observability policy itself; it does not just consume telemetry to raise alerts |
| Your differentiator | Directly leverages your ALNS/metaheuristics work instead of treating it as a side feature |
| Systems depth | Kubernetes, OpenTelemetry, distributed traces, load generation, fault injection, streaming data, SLOs |
| Big-data angle | High-volume telemetry ingestion, sampling, aggregation, retention, and online decision-making |
| Research quality | Baselines, ablation studies, multi-objective optimization, reproducible fault benchmarks |
| Recruiter signal | Strong for SRE, distributed systems, platform engineering, cloud, data infrastructure, and ML systems roles |
| Demo value | Inject a fault; show adaptive instrumentation and better root-cause evidence at lower cost |

## Ruthless Scope Rules

Do **not** build “Datadog but student-made.” You cannot beat Datadog, Grafana, New Relic, or OpenTelemetry on breadth.

Do **not** lead with an LLM incident copilot. That is garnish, not a contribution. Add it only at the end to summarize evidence your system collected.

Do **not** invent a new animal-inspired optimizer. The metaheuristics field is saturated with hundreds of newly proposed algorithms, which makes a superficial “novel algorithm” claim unconvincing unless supported by serious theory and broad benchmarking. [^2_5]

Your contribution is instead:

> **Can adaptive metaheuristic telemetry policies preserve failure-diagnosis quality under a constrained observability budget better than static head sampling, uniform sampling, and simple heuristic policies?**

That is specific, defensible, and publishable in the sense that it has a falsifiable research claim.

## Experimental Setup

Deploy a realistic benchmark application on Kubernetes:

- **Target system:** Online Boutique, TrainTicket, DeathStarBench, or a small custom e-commerce/payment microservice workload
- **Telemetry:** OpenTelemetry traces, Prometheus metrics, structured logs; Kafka/Redpanda as the streaming backbone
- **Fault injection:** Pod restarts, CPU throttling, memory pressure, latency injection, packet loss, database slowdown, noisy neighbor, and bad deployments
- **Optimizer:** ALNS initially; compare against NSGA-II or MOEA/D if time permits
- **Storage:** ClickHouse for high-volume telemetry analytics; object storage for retained raw traces
- **Visualization:** Grafana plus a custom policy-explanation interface

Prior work has demonstrated that trace-derived sequences can detect anomalous microservice behavior and release-over-release regressions, while combined trace and profiling data captures context that individual metrics miss. [^2_1][^2_2]

## Evaluation That Matters

Measure more than model F1:

- **Detection quality:** precision, recall, F1, PR-AUC, time-to-detect
- **Diagnosis quality:** whether the root-cause service/fault type is correctly identified in top-$k$
- **Observability cost:** traces retained, log volume, storage, network egress, ingestion cost
- **Application overhead:** added CPU, memory, p95/p99 latency
- **Reliability impact:** SLO-violation minutes and mean time to recovery
- **Adaptivity:** performance before, during, and after traffic spikes or changing failure patterns
- **Optimization quality:** Pareto fronts and hypervolume versus fixed policies

A valid conclusion can be negative. If ALNS does **not** beat a carefully designed adaptive heuristic, report that honestly and analyze why. That is still much more credible than manufacturing “95% accuracy” on a synthetic, poorly defined anomaly dataset.

## Deliverables That Impress

- Reproducible Docker Compose/Kubernetes deployment with infrastructure-as-code
- A synthetic workload generator and labeled chaos/fault-injection scenarios
- Telemetry-policy engine with pluggable optimizers
- OpenTelemetry Collector integration or a policy gateway
- Benchmark dataset and experiment scripts
- A paper-style report: problem, system design, baselines, methodology, results, threats to validity
- Short demo: constrained budget, traffic spike, injected dependency failure, policy adaptation, diagnosis outcome


## Two Other Worthy Directions

### Carbon- and SLO-Aware Kubernetes Scheduling

Develop an ALNS-based scheduler that places workloads across nodes or simulated regions to minimize cost and carbon intensity while satisfying latency, availability, and resource constraints. This is excellent, but evaluation becomes harder because realistic regional carbon and cloud-pricing simulations can distract from your core contribution.

### Streaming Data Pipeline Self-Tuner

Build a system that automatically tunes Kafka/Flink/Spark-streaming configuration—parallelism, batching, partitioning, retention, backpressure thresholds, autoscaling—for changing workload distributions. Optimize p99 latency, throughput, cost, and exactly-once/reliability constraints. This is arguably more data-engineering-heavy but has less immediate visual appeal than OptiTrace.

## My Verdict

Build **OptiTrace**.

It is hard in the correct way: it demands distributed-systems engineering, experimental rigor, streaming/data infrastructure, cloud deployment, observability knowledge, and genuine optimization. It has no overlap with your audit/compliance projects except your general ability to build systems—and it gives your ALNS work a serious application rather than forcing it into a generic ML pipeline.
<span style="display:none">[^2_10][^2_11][^2_12][^2_13][^2_14][^2_15][^2_6][^2_7][^2_8][^2_9]</span>

<div align="center">⁂</div>

[^2_1]: https://journalofcloudcomputing.springeropen.com/articles/10.1186/s13677-022-00296-4

[^2_2]: https://www.sciencedirect.com/science/article/abs/pii/S0164121223003126

[^2_3]: http://www.ijci.zu.edu.eg/index.php/ijci/article/download/73/62/148

[^2_4]: https://link.springer.com/article/10.1007/s10479-021-04496-0

[^2_5]: https://arxiv.org/abs/2501.14769

[^2_6]: https://vixra.org/pdf/2404.0081v1.pdf

[^2_7]: https://www.mobt3ath.com/uplode/book/book-83984.pdf

[^2_8]: https://opus.lib.uts.edu.au/bitstream/10453/148857/2/electronics-10-00101.pdf

[^2_9]: https://www.sciencedirect.com/science/article/abs/pii/B9780128133149000104

[^2_10]: https://dl.acm.org/doi/abs/10.1007/s00521-021-05960-5

[^2_11]: https://www.sciencedirect.com/topics/computer-science/metaheuristic-optimization-algorithm

[^2_12]: https://slogix.in/machine-learning/advanced-metaheuristic-optimization-techniques-in-applications-of-deep-neural-networks-a-review/

[^2_13]: https://wjaets.com/content/future-reliability-engineering-integrating-next-gen-observability-cloud-native

[^2_14]: https://toubkal.imist.ma/handle/123456789/33335

[^2_15]: https://ijeret.org/index.php/ijeret/article/view/561


---

# I am thinking since I have worked already a month on the ogc lg cns challenge, should I improve that until it becomes flagship worthy?

**Yes—probably.** If you have already spent a month on the LG CNS Optimization Grand Challenge, abandoning it for a new project would likely be a mistake **unless your current work is only a basic heuristic with no experimental depth**. The competition itself is centered on a real industrial block-packing and scheduling problem, with evaluation explicitly covering algorithm performance, technical-report quality, and code quality/reproducibility. [^3_1]

But be ruthless: **a good leaderboard solution is not automatically a flagship project.** “I implemented ALNS for a shipyard puzzle” is respectable; it will not by itself put you in the tier you are aiming for.

## The Honest Verdict

Turn it into a flagship **only if you elevate it from contest optimization to an adaptive decision-support and research system.**

A top-college-style project usually has:

- A precise problem formulation with realistic constraints
- A technical contribution beyond combining familiar algorithms
- Strong baselines and ablation experiments
- Reproducible infrastructure and data pipelines
- An honest analysis of trade-offs, failure cases, and limitations
- A useful artifact: benchmark, framework, solver library, paper, or deployable system

This particular challenge is a good raw foundation because the target problem combines block packing and scheduling under industrial constraints, rather than being a made-up “AI optimization” application. [^3_1][^3_2]

## What Is Not Enough

These are **not** flagship-worthy on their own:

- “I used ALNS, simulated annealing, GA, and got a better score.”
- “I tuned many hyperparameters until the leaderboard improved.”
- “I built a Streamlit UI around the solver.”
- “I used an LLM to explain the schedule.”
- “My custom mutation operator is novel” without rigorous evidence across instances.
- “It performs well” without comparison against public baselines, fixed compute budgets, and multiple random seeds.

Also, do not waste time inventing yet another named metaheuristic. The field already has an enormous and growing number of algorithms; a meaningful contribution is usually better evaluation, adaptation, hybridization, or systems integration—not an animal-inspired rebrand. [^3_3]

## The Flagship Upgrade

### **ShipyardOS: A Real-Time, Robust, Multi-Objective Block-Yard Optimizer**

Convert your competition work into a system that produces—and continuously repairs—shipyard plans as conditions change.

Your research question:

> Can a disruption-aware, multi-objective ALNS generate and repair block-yard packing and scheduling plans with better robustness and operational trade-offs than static optimization policies?

Instead of optimizing only the contest score, optimize a Pareto trade-off across:

- Yard utilization and spatial fragmentation
- Block movement/rehandling cost
- Completion time and crane/truck travel
- Late-delivery penalties
- Schedule stability: how much changes after a disruption
- Energy, safety-zone, or congestion proxies
- Solver runtime and quality under a fixed decision deadline

That transforms it from “solving a puzzle” into an **online industrial optimization system**.

## Add the Missing Hard Parts

### Dynamic disruptions

Support events the original static formulation probably abstracts away:

- A high-priority block arrives early
- A fabrication delay shifts a downstream task
- A crane or transport lane becomes unavailable
- A block changes dimensions or due date
- Capacity temporarily drops in one zone
- A previously committed plan cannot be freely rewritten

Your solver should perform **warm-started repair**, retaining as much of the prior plan as possible while restoring feasibility. Measure both recovery quality and the number/cost of plan changes.

### Strong hybrid solver

Use the right technique for each part:


| Subproblem | Suitable method |
| :-- | :-- |
| Initial feasible solution | Constructive heuristic, CP-SAT, greedy priority rules |
| Large-scale improvement | ALNS with destroy/repair operators |
| Local feasibility repair | Constraint programming or MILP on a small neighborhood |
| Operator selection | Adaptive weights, contextual bandit, or learned selection policy |
| Dynamic replanning | Warm-start ALNS with stability penalties |
| Final trade-off selection | NSGA-II, MOEA/D, or epsilon-constraint runs |

The objective is not to add algorithms for decoration. Each component must address a visible failure mode: infeasibility, slow recovery, premature convergence, or unstable schedules.

## Make It Cloud And Data Heavy

This is where you can create the bridge to cloud, big data, and observability without bolting on a random dashboard.

- **Event-driven ingestion:** model arrivals, revisions, resource status, and constraints as events through Kafka or Redpanda
- **State store:** persist yard layout, block metadata, plan versions, and resource availability in PostgreSQL; use spatial indexing where helpful
- **Optimizer service:** containerized Python/C++ service exposed by gRPC or FastAPI
- **Orchestration:** Kubernetes, with a queue for optimization jobs and time-limited solver runs
- **Observability:** OpenTelemetry traces around solve cycles, Prometheus metrics for objective improvement, feasibility rate, operator acceptance rate, latency, queue lag, and replan churn
- **Experiment tracking:** MLflow or a structured experiment store containing seeds, instance versions, configs, compute budgets, and outcomes

This makes the platform a serious event-driven optimization system, while maintaining one coherent story: **operations generate changing state; the solver reacts; observability verifies the solver and system behavior.**

## Evaluation Standard

Report results over a suite of generated scenario families—not one best screenshot.


| Test | What it proves |
| :-- | :-- |
| Static instances | Solution quality versus official score/baselines |
| Multiple random seeds | Reliability, variance, and robustness |
| Fixed time budgets | Fairness against other solvers |
| Ablation study | Value of each destroy/repair operator, local search, and adaptive selection |
| Stress test | Scaling with blocks, zones, resources, and event rate |
| Disruption scenarios | Replan latency, recovery quality, and schedule stability |
| Pareto analysis | Trade-offs between efficiency, stability, movement cost, and runtime |

Use the official challenge requirements as your baseline artifact: the organizers call for algorithm code and a technical report, and finalists’ submissions are intended to be open-sourced. [^3_1] A clean, reproducible extension repository is therefore completely aligned with the competition’s standards rather than artificial resume padding.

## The Portfolio Narrative

Avoid saying:

> Built an ALNS solution for an LG CNS competition.

Say something like:

> Built **ShipyardOS**, an event-driven, cloud-native decision system for disruption-aware block-yard packing and scheduling. Designed a hybrid ALNS + CP repair solver that re-optimizes under operational disruptions, exposes multi-objective efficiency–stability trade-offs, and is evaluated through reproducible scenario benchmarks and fixed-budget ablations.

Only use claims such as “improved by 18%” after you have a proper experiment table and can specify the baseline, instances, seed count, and budget.

## Decision Rule

Continue with it if you can honestly answer **yes** to at least four of these:

- Can you access or generate enough realistic instances and disruption scenarios?
- Is your current solver already reasonably competitive, so improvement work is meaningful?
- Do you have 8–12 weeks to build the dynamic, evaluated version?
- Can you define at least three credible nontrivial baselines?
- Can you deploy the optimization process as an event-driven service rather than a notebook?
- Are you genuinely willing to write the report and run experiments, not only code the solver?

If the answer is yes, this is stronger and more authentic than dropping everything to start yet another “observability platform.”
<span style="display:none">[^3_10][^3_11][^3_12][^3_13][^3_14][^3_15][^3_16][^3_4][^3_5][^3_6][^3_7][^3_8][^3_9]</span>

<div align="center">⁂</div>

[^3_1]: https://ogc2026.devpost.com/

[^3_2]: https://www.morningstar.com/news/pr-newswire/20260609cn77982/lg-cns-hosts-optimization-grand-challenge-2026-to-tackle-real-world-industrial-challenges-using-mathematics

[^3_3]: https://arxiv.org/abs/2501.14769

[^3_4]: https://www.stralsakerhetsmyndigheten.se/globalassets/cns-2026-country-review-report-for-sweden.pdf

[^3_5]: https://www.scribd.com/document/479315249/ogc-gateway-process-review-5-operations-review-benefits-realisation

[^3_6]: https://www.collaborative-ai.org/publications/ruhdorfer25_tmlr.pdf

[^3_7]: https://www.icao.int/sites/default/files/sp-files/ESAF/Documents/meetings/2016/Air Traffic Services System Capacity 2016/1 Network Operations Planning.pdf

[^3_8]: https://www.thoughtrock.com/wp-content/uploads/OGC_Case_Study.pdf

[^3_9]: https://finance.yahoo.com/sectors/technology/articles/lg-cns-hosts-optimization-grand-120000751.html

[^3_10]: https://docs.ogc.org/per/16-034.html

[^3_11]: https://docs.ogc.org/per/23-059.html

[^3_12]: https://www.un.org/globalgeospatial/sites/default/files/2026-05/31_july_cr-3_introduction_standards.pdf

[^3_13]: https://www.ogc.org/research/active-initiatives/

[^3_14]: https://www.linkedin.com/posts/jihye-aka-wisejung_ogc2026-lgcns-optimization-activity-7464835614446653440-wiRj

[^3_15]: https://www.ogc.org/

[^3_16]: https://earthobservations.org/about-us/events/geo-week-2023/statements/geo-19-plenary-ogc


---

# 1st answer is I don't know, is it available online? coz I don't have any ships nearby...

all others probably yes, I am all in to put in the effort learn and do it
but I need the motivation, if it is a good worthy project that motivation is half full already...
also what do the high paying companies expect in the projects part? we will make something accordingly...

Yes, the shipyard problem and data are **fully online and downloadable**—you don’t need to be anywhere near a real shipyard. The Optimization Grand Challenge 2026 is a virtual global competition with public problem description and anonymized industrial data you can work on from Hyderabad. [^4_1][^4_2][^4_3][^4_4][^4_5]

If you grow your OGC project into the disruption-aware, end-to-end system we discussed, it is absolutely “high-paying-company worthy”.

***

## Is the shipyard problem available online?

- OGC 2026 is a **global online competition** hosted by LG CNS and the Korean Institute of Industrial Engineers; teams worldwide download the data and submit programs remotely. [^4_2][^4_3][^4_4][^4_6]
- The core problem, “The Grand Shipyard Puzzle: Pack the Block, Beat the Clock”, is documented on the official site with a **problem description and dataset** for shipyard block spatial allocation and movement optimization. [^4_1][^4_7][^4_3][^4_8][^4_5]
- The data is built from a major Korean shipbuilder’s real shipyard logistics and then anonymized and simplified for security, so you are still working on a realistic industrial optimization scenario. [^4_2][^4_4][^4_6]

So the answer to your “I don’t know, is it available online?” is: **yes, fully online, realistic, and designed specifically so students like you can work on it from anywhere.**

***

## Is this a genuinely worthy flagship project?

Short answer: **yes, if you elevate it beyond a leaderboard solver.**

Why it is inherently strong:

- It’s a **real-world industrial problem**: optimizing block placement and scheduling in a constrained shipyard, where poor decisions cause huge delays and costs in large-vessel assembly. [^4_2][^4_4][^4_6]
- The challenge is positioned as an **elite optimization tournament**; participants include university students, researchers, and professionals from companies like IBM, Huawei, Samsung, Hyundai, etc., with nearly a thousand teams from dozens of countries. Competing here puts you in a serious global context. [^4_2][^4_4][^4_6]
- Finalist algorithm code is explicitly intended to be **open-sourced to the global community**, which means the organizers expect implementations that can be reused and studied, not just hacky contest scripts. [^4_1][^4_3][^4_9]

If you turn your current solution into an **event-driven, disruption-aware optimizer with proper experiments and system design**, it hits the same vibe as projects top students at MIT/Harvard publish around operations research and industrial AI: serious problem, clear formulation, hybrid algorithm, strong baselines, and a reproducible system.

You already have a month of work invested—that’s a good foundation. The motivation piece comes from knowing this isn’t “just a competition submission”; it can become your signature system-level optimization project.

***

## What do high-paying companies expect from student projects?

Across multiple hiring guides and portfolio reviews, a clear pattern shows up: top companies care far more about **how you build and reason** than about raw project count. [^4_10][^4_11][^4_12][^4_13][^4_14]

### 1. Real problem, not toy app

- Recruiters and hiring managers now look for projects that **solve genuine pain points**—not another to-do app or unedited tutorial clone. [^4_11][^4_14]
- Strong examples they mention include AI code review assistants, predictive monitoring platforms, and end-to-end ML systems that address real operational or business issues. [^4_11][^4_14]


### 2. End-to-end ownership

- The most valuable projects are **end-to-end products**: you define the problem, design the system, collect/process data, implement algorithms, deploy, monitor, and iterate. [^4_12][^4_14]
- Big tech explicitly values projects that show you can own something from frontend/backend through deployment and maintenance, not just write a model in a notebook. [^4_12][^4_11]


### 3. Depth over quantity

- Modern advice from ex-FAANG engineers is blunt: **traditional shallow projects are “dead”**; one sophisticated, deeply understood system beats five basic CRUD apps. [^4_11][^4_12]
- The emphasis is on depth: complex trade-offs, careful design, and clear metrics, not a long list of incomplete repos. [^4_11][^4_14]


### 4. Systems thinking and scalability

- Companies like Amazon and Google especially look for **data structures, algorithms, and scalable systems**—things that demonstrate you can think about performance, reliability, and customer experience at scale. [^4_13]
- They value monitoring, error handling, CI/CD, and production-level thinking, not just code that works on your machine. [^4_11][^4_14]


### 5. Alignment with their tech focus

- Different top companies bias towards certain domains: Amazon cares about scalable, efficient systems; Apple about design and UX; Netflix about data-driven decisions and recommendation-type systems; Meta about AI/AR/social systems; Google about big data, AI, and cloud. [^4_13]
- Your projects should show relevant strengths for the kinds of companies/roles you’re targeting—distributed systems and optimization are strongly aligned with cloud/SRE/platform/data-infra roles. [^4_13][^4_14]


### 6. Documentation, hosting, and storytelling

- A strong README, demo video, and **live deployment link** materially improve how recruiters perceive your projects, because they show professionalism and communication skills. [^4_10][^4_14]
- Open-source contributions and collaboration on shared repos are also highlighted as signals of teamwork and ability to handle complex codebases. [^4_10][^4_13]

***

## Shaping your OGC project to match those expectations

You want motivation, so let’s map your shipyard optimizer directly onto what these companies want:

- **Real problem:** You’re solving block packing and movement scheduling in a constrained shipyard, based on real industrial data—exactly the kind of “hard operations problem” hiring managers mention when they talk about impactful projects. [^4_2][^4_4][^4_6]
- **End-to-end ownership:** You can turn it into a cloud service: data ingestion, optimization engine (ALNS + hybrid methods), API, frontend, deployment on Kubernetes, plus observability (metrics/traces/logs) for the solver itself. That screams “systems thinker” rather than “just coder.” [^4_3][^4_14]
- **Depth, not breadth:** Instead of building three unrelated small apps, you go deep into one complex system with: a clear formulation; strong baselines; ablations; disruption scenarios; and properly reported metrics. That is exactly the “depth over quantity” rule. [^4_11][^4_12]
- **Scalability and reliability:** You can fix time budgets for solving, simulate growing yard size and event rates, and show how your system behaves under load—a direct demonstration of scalability thinking that Amazon/Google-style teams care about. [^4_13][^4_14]
- **Storytelling and polish:** You can publish a clean open-source repo (which matches the competition’s open-source expectation), write a technical report, host a small web UI for visualizing yard layouts and re-planning, and record a demo. That aligns with the “document, host, showcase” advice. [^4_1][^4_3][^4_10]

If we build it this way, your project will not read like “I did a contest once.” It will read like:

> “I built an event-driven optimization system for a real industrial logistics problem, with a hybrid metaheuristic solver, reproducible experiments, and cloud deployment.”

That is exactly the kind of line that makes high-paying companies stop and ask follow-up questions in an interview.

***

**Bottom line:**

- Yes, the OGC shipyard problem and data are online and realistic. [^4_1][^4_2][^4_3][^4_4][^4_5]
- If you turn your existing month of work into a **cloud-native, disruption-aware optimization platform with serious experiments**, it absolutely meets the bar that top companies and top universities look for. [^4_11][^4_13][^4_14]

If you want, next step we can lock in a concrete **roadmap for this project** (phases, deliverables, evaluation plan) so that every week you spend on it pulls you closer to that “flagship-worthy” bar instead of drifting.
<span style="display:none">[^4_15]</span>

<div align="center">⁂</div>

[^4_1]: https://ogc2026.devpost.com/

[^4_2]: https://www.lgcns.com/us/newsroom/press/detail.OGC-2606-2

[^4_3]: https://internshala.com/competitions/optimization-grandchallenge-2026-2/

[^4_4]: https://www.chosun.com/english/industry-en/2026/07/22/DVFSHISUGFFJJEC5W4UYZY3JCU/

[^4_5]: https://optichallenge.com/problem-description

[^4_6]: https://news.nate.com/view/20260723n00324

[^4_7]: https://www.linkedin.com/posts/gurobi-optimization_lg-cns-optimization-grand-challenge-2026-activity-7460182097627033600-6hMj

[^4_8]: https://www.youtube.com/watch?v=wgHiPFfGe7w

[^4_9]: https://ime.postech.ac.kr/ime/news/seminar.do?mode=view\&articleNo=47307

[^4_10]: https://www.linkedin.com/posts/propeers_3-projects-that-get-interviews-activity-7394015630414442496-bjnL

[^4_11]: https://www.youtube.com/watch?v=8gAs3mN_11U

[^4_12]: https://www.instagram.com/reel/DSEE9Q3kSIk/

[^4_13]: https://www.linkedin.com/posts/avinash-kumar-gupta-29a3772ab_want-to-get-shortlisted-by-top-tech-giants-activity-7311643135757959168-AFWq

[^4_14]: https://www.youtube.com/watch?v=OfkYUaCp3mc

[^4_15]: https://www.instagram.com/p/DbISOXwCSN1/


---

# nig I already participated in ogc I was at 260 position, and only top 40 move on to the next phase so I was thinking of maybe improving my current solution for that challenge abit, and then making stuff around it to make it a mango/fang wanted project that people will crave to see on resumes, and once the algorithm of the top people are open sourced maybe I can plug that in instead or parts of it and make something big using that great stuff that they made... so something useful using the best solution will make a pretty good international recognition right

Yes—**this is now the right strategy**, with one important correction: don’t wait passively for the top-40 code and then build a wrapper around it. Use the released solvers as **baselines, components, and research artifacts**, but make the flagship contribution your own: an operational system that can choose, run, compare, monitor, and repair optimization policies under changing conditions.

Your rank of **260th out of 958 global teams** is roughly top 27%. That is respectable, but it is not the achievement to sell. The story is: *you competed on a real industrial optimization problem, learned exactly where your solver failed, then built a production-style optimization platform around those lessons.* [^5_1]

## First: the harsh truth

“Use the winning algorithm” does **not** itself earn international recognition.

Why:

- Finalist code and technical reports are expected to become public, so anyone can clone or invoke them. [^5_2][^5_3][^5_4]
- If your main work is a UI, API, or dashboard around a winner’s solver, an interviewer will correctly ask: **“What is your technical contribution?”**
- You cannot claim the winner’s result, novel algorithm, or performance as yours.
- It may be licensed restrictively, architecturally hard to reuse, tied to competition data formats, or too slow/brittle for continuous replanning—verify its license and attribution requirements before incorporating any code.

But that same openness is a massive advantage: it gives you credible state-of-the-art baselines that student projects rarely have. OGC explicitly states that finalist submissions include algorithm code and technical reports and will be released openly after the competition. [^5_2][^5_4][^5_5]

## The real flagship

### **ForgeOpt: Benchmarking and Operating Industrial Optimizers**

Build a cloud-native optimization-control platform for dynamic spatial allocation and scheduling.

It accepts changing operational events—new blocks, delayed work, altered dimensions, unavailable yard zones, crane outages, changed deadlines—and decides:

1. **Whether to re-optimize** or preserve the existing plan.
2. **Which solver/configuration to use** for this instance and time budget.
3. **How much of the previous plan may change** to restore feasibility without operational chaos.
4. **Which trade-off to recommend**: utilization, movement cost, lateness, runtime, or schedule stability.
5. **How confidently the system can make that recommendation**, based on historical solver outcomes.

Your solver is one plug-in. Your strengthened OGC solver is another. Later, public finalist solvers become additional independently attributable plug-ins.

The novelty is not “I call the best solver.” It is:

> **Can portfolio-based algorithm selection and warm-start repair improve solution quality and plan stability under real-time industrial disruptions compared with always rerunning a single static solver?**

That is a proper computer-science and operations-research question. It combines your existing ALNS work, cloud/event systems, big-data experimentation, and observability into one coherent project rather than treating each as resume decoration.

## Why This Is Better

| Weak version | Flagship version |
| :-- | :-- |
| Submit one solver once | Operate several solver policies over continuous events |
| Maximize contest score | Optimize quality, feasibility, latency, stability, and cost |
| One static dataset | Scenario generator with reproducible disruption streams |
| Winner’s code is copied | Winner’s code is a cited, isolated baseline plug-in |
| Dashboard shows a layout | System makes a measurable solver-selection/replanning decision |
| “Uses ALNS” | Empirically validates when ALNS, CP/MIP, or another solver wins |
| One best run | Fixed-budget, multi-seed benchmark with failure analysis |

## Your Contribution Boundary

Keep this boundary crystal clear on GitHub, in your report, and in interviews:


| Artifact | Ownership statement |
| :-- | :-- |
| Your OGC solver | “Implemented and tuned by me; originated during OGC 2026.” |
| Finalist solvers | “Third-party open-source baselines; used with license and full attribution.” |
| Plugin interface / adapters | “Designed and implemented by me.” |
| Event simulator / disruption model | “Designed and implemented by me.” |
| Algorithm selector | “Designed and evaluated by me.” |
| Warm-start / plan-repair layer | “Designed and implemented by me.” |
| Evaluation harness / experiments | “Designed and executed by me.” |
| UI, APIs, deployment, observability | “Designed and implemented by me.” |

If a released finalist implementation is exceptional, do **not** replace your work with it. Wrap it behind a consistent API such as:

```text
solve(instance, incumbent_plan, time_budget, objectives) -> plan, metrics, trace
```

Then measure it fairly against your own ALNS, a simple greedy baseline, and perhaps CP-SAT/MIP for smaller instances. The best infrastructure projects let different implementations compete under the same contract.

## The “FAANG/MANGA” Signal

High-paying companies do not hire because a resume says “used advanced metaheuristics.” They want evidence that you can work through ambiguity, make engineering trade-offs, measure results, and own a system end to end. Reviewers can use public past work to understand the technologies a candidate knows and how they architect solutions; a passion project is most useful when the candidate can walk through it deeply. [^5_6]

ForgeOpt can demonstrate the signals relevant to several teams:


| Target area | What ForgeOpt proves |
| :-- | :-- |
| Google / distributed systems | Event-driven architecture, optimization at scale, reproducible experimentation, SLO-aware service design |
| Amazon / AWS | Cost/latency trade-offs, reliability, queues, autoscaling, operational metrics, ownership |
| Meta / systems infrastructure | High-throughput event handling, resource optimization, performance analysis |
| Microsoft / Azure | Cloud deployment, solver service interfaces, enterprise-style decision support |
| Databricks / Uber / Palantir | Data pipelines, experimentation, optimization, operational decision systems |
| Quant / supply-chain tech | ALNS, scheduling, packing, algorithm portfolios, benchmarks, rigorous evaluation |

The actual differentiator is being able to defend every design decision—not merely mentioning the brand names.

## The Architecture

Build in this order; do not prematurely create Kubernetes complexity.

### 1. Solver laboratory

- Normalize the OGC instance format into a documented internal schema.
- Create a common solver interface and adapters for your existing ALNS, greedy heuristics, and a small-instance exact/CP-SAT baseline.
- Log every solve: instance features, seed, time budget, objective vector, feasibility, run time, improvement curve, and returned plan.
- Store results in Parquet/DuckDB first; use PostgreSQL if you need an application state store.

**Output:** a reproducible benchmark CLI and experiment registry—not a dashboard.

### 2. Dynamic scenario engine

- Generate event streams that modify an initial plan: arrivals, cancellations, deadline revisions, size changes, zone closure, resource outage.
- Maintain a fixed, versioned scenario suite; do not tune on the same scenarios you later use to report success.
- Support warm-start repair with a schedule-stability penalty, so unchanged assignments are valued where possible.

**Output:** instances plus ground-truth disruption history and an evaluator.

### 3. Portfolio selector

Start simple:

- Static best solver per time budget
- Rule-based choice from instance features
- Multi-armed bandit or contextual bandit only after you have enough runs
- Optional ALNS configuration selection based on instance characteristics

The selector must beat “always use the strongest released solver” on an operational objective, such as mean quality under a strict latency deadline or recovery quality after disruptions. Otherwise, remove it; that honesty will impress more than forced ML.

### 4. Cloud service

- Redpanda/Kafka for event streams
- FastAPI/gRPC optimizer service
- Docker Compose for a one-command local demo
- Kubernetes only after the local system is stable
- GitHub Actions for tests, linting, benchmark smoke tests, and image builds


### 5. Observability layer

Instrument **the optimizer itself**, not just the infrastructure:

- p50/p95/p99 solve latency
- Feasible-plan rate
- Objective improvement over time
- Replan churn: percentage of blocks whose assignment/time changed
- Queue lag and event-to-plan latency
- Memory/CPU per solver
- Solver-selection distribution and regret versus offline best solver
- Trace IDs connecting an incoming disruption event to a solve, plan version, and decision

That gives you a compelling demo: a disruption enters; the system selects a solver; a new plan appears; you show latency, stability cost, and the evidence behind the decision.

## The Evaluation Bar

Your report should answer these questions:

- Does warm-started repair restore feasibility faster than solving from scratch?
- How much objective quality is sacrificed to preserve schedule stability?
- Under 10 seconds, 60 seconds, and 5 minutes, which solver is best—and is it consistent?
- Can an algorithm portfolio beat the best single solver **on average**, across scenario families?
- What failures happen: infeasibility, timeouts, poor recovery, excessive plan churn, or instability?
- Does the cloud orchestration add unacceptable decision latency?

This is the standard that makes the project credible. Your recent solver work already focused on representative tests, deadline correctness, profiling, and evidence-based tuning—the exact discipline you should now promote into the project’s public methodology. [^5_7]

## Recognition: Set The Right Goal

“International recognition” is possible, but it does **not** come automatically from a public repo or from integrating top-40 code. The OGC contest has a real international audience—958 teams were reported in 2026, and previous participants included students from Imperial College London and Eindhoven University of Technology—so publishing a serious extension gives you an authentic global context. [^5_8][^5_1]

The realistic high-value outcomes are:

- A public repository people can actually reproduce and reuse
- A strong technical blog/report comparing public finalist approaches fairly
- A well-documented benchmark and plugin API that others can contribute to
- A credible demo for SRE/platform/data/optimization interviews
- Potential open-source visibility if you write to the finalist authors with a clear contribution and ask them to validate or contribute an adapter

The ambitious outcome is an arXiv-style technical paper or workshop submission. Do that only after you have a crisp contribution and reproducible results—not as branding.

## What To Do Now

You are still in the competition ecosystem, so split your time:

- **80%:** Improve your current solver while you understand the instance format, constraints, and scoring function.
- **20%:** Refactor only the parts necessary for a clean internal solver API, profiling, reproducible seed/configuration handling, and results logging.
- **After finalist release:** add each public solver only if its license permits it, preserve its attribution and commit history where required, and write an adapter plus an independent benchmark.
- **After the competition:** shift fully to ForgeOpt’s dynamic replanning, algorithm-selection, cloud deployment, and evaluation framework.

Do not build the frontend now. Earn the dashboard with real experiments first.

## Resume Version

After you build and measure it, a truthful resume bullet could be:

> Built ForgeOpt, a cloud-native platform for disruption-aware shipyard block allocation and scheduling; designed a pluggable solver benchmark and warm-started optimization workflow, evaluating ALNS, heuristic, and open-source baseline solvers under fixed runtime and plan-stability constraints.

Then add actual numbers only when verified:

> Achieved $x\%$ lower recovery cost / $y\%$ lower replan latency than the best static policy across $n$ held-out disruption scenarios.

**My mentor verdict:** you should absolutely continue. Your 260 rank is not a reason to abandon this; it gives the project a real origin story and a concrete technical gap to attack. But the thing companies will crave is not “I used the top solver.” It is **“I turned a global industrial optimization challenge into a rigorous, cloud-native decision platform, and I can prove where it works, where it fails, and why.”**
<span style="display:none">[^5_10][^5_11][^5_12][^5_13][^5_14][^5_15][^5_16][^5_9]</span>

<div align="center">⁂</div>

[^5_1]: https://www.chosun.com/english/industry-en/2026/07/22/DVFSHISUGFFJJEC5W4UYZY3JCU/

[^5_2]: https://ogc2026.devpost.com/

[^5_3]: https://www.linkedin.com/posts/gurobi-optimization_lg-cns-optimization-grand-challenge-2026-activity-7460182097627033600-6hMj

[^5_4]: https://internshala.com/competitions/optimization-grandchallenge-2026-2/

[^5_5]: https://ime.postech.ac.kr/ime/news/seminar.do?mode=view\&articleNo=47307

[^5_6]: https://www.holloway.com/g/technical-recruiting-hiring/sections/prior-work-assessment

[^5_7]: https://www.perplexity.ai/search/64fc51d4-5afa-455f-90a2-cc14c5455444

[^5_8]: https://www.lgcns.com/us/newsroom/press/detail.OGC-2606-2

[^5_9]: https://www.lg.co.kr/media/release/29411

[^5_10]: https://optichallenge.com/

[^5_11]: https://www.newspim.com/news/view/20250926000083

[^5_12]: https://www.sedaily.com/NewsView/2GY1W9MTPN

[^5_13]: https://optichallenge.com/problem-description

[^5_14]: https://www.ogc.org/

[^5_15]: https://www.blockchain-council.org/career-advice/portfolio-first-tech-hiring-projects-github-proof-resume-interviews/

[^5_16]: https://soltech.net/what-do-hiring-managers-actually-look-for-in-a-github-portfolio/


---

## Recommended Title

**ForgeOpt: A Cloud-Native Platform for Disruption-Aware Industrial Optimization and Solver Portfolio Selection**

## Abstract

Industrial planning problems such as shipyard block allocation and movement scheduling involve tightly coupled spatial, temporal, and resource constraints. Although metaheuristic and mathematical optimization solvers can produce high-quality plans for static instances, real operations are dynamic: blocks arrive unexpectedly, deadlines change, capacity becomes unavailable, and frequent replanning can cause costly instability. This project presents **ForgeOpt**, a cloud-native decision-support platform for disruption-aware industrial optimization.

ForgeOpt models operational changes as an event stream and maintains versioned planning states. It provides a pluggable solver framework that supports custom adaptive large neighborhood search (ALNS) methods, constructive heuristics, constraint-programming/exact baselines for smaller instances, and appropriately attributed open-source solvers. Given a disruption and a fixed decision deadline, the system selects or configures a solver, warm-starts from the existing plan, and generates a repaired plan that balances solution quality, feasibility, runtime, and plan stability. The platform records detailed experiment and operational data, including objective values, solve-time distributions, feasibility rates, replan churn, and resource utilization.

The system will be evaluated on the LG CNS Optimization Grand Challenge shipyard block allocation and movement problem, extended with reproducible disruption scenarios such as delayed arrivals, revised dimensions, changed due dates, and temporary yard-zone outages. The central research question is whether solver portfolios and warm-started repair policies outperform a single static optimization policy under strict runtime and stability constraints. ForgeOpt aims to provide a reproducible benchmark and operational framework for studying real-time industrial optimization rather than a one-time competition solver.

A good abstract should clearly state the problem, project purpose, method, expected results, and significance without making unverified performance claims. [^6_3][^6_6][^6_7]

## Shorter College Version

**Title:** *ForgeOpt: Disruption-Aware Shipyard Planning Using Adaptive Optimization*

**Abstract:**
ForgeOpt is a cloud-native optimization platform for dynamic shipyard block allocation and movement planning. It extends static optimization approaches by handling real-world disruptions such as delayed block arrivals, updated deadlines, yard-zone unavailability, and resource failures. The system uses a pluggable solver architecture supporting ALNS, heuristic, constraint-programming, and open-source baseline solvers. It performs warm-started replanning to preserve as much of the existing schedule as possible while restoring feasibility and improving operational efficiency. ForgeOpt evaluates trade-offs among solution quality, solver runtime, feasibility, and schedule stability under fixed decision deadlines. The project uses the LG CNS Optimization Grand Challenge shipyard problem and reproducible simulated disruption scenarios to study whether adaptive solver selection and plan-repair strategies outperform a single static solver. The outcome is intended to be a reproducible industrial-optimization benchmark and decision-support system.
<span style="display:none">[^6_1][^6_10][^6_2][^6_4][^6_5][^6_8][^6_9]</span>

<div align="center">⁂</div>

[^6_1]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6398294/

[^6_2]: https://www.youtube.com/watch?v=BjvmDv42hLQ

[^6_3]: https://undergradresearch.missouri.edu/how-to-write-an-abstract/

[^6_4]: https://www.springernature.com/gp/authors/campaigns/writing-a-manuscript/titles-abstracts-keywords

[^6_5]: https://www.hyperwriteai.com/aitools/abstract-to-title-generator

[^6_6]: https://writing.wisc.edu/handbook/assignments/writing-an-abstract-for-your-research-paper/

[^6_7]: https://urc.ucdavis.edu/how-write-abstract

[^6_8]: https://paperguide.ai/paper-title-generator/

[^6_9]: https://www.scribbr.com/dissertation/abstract/

[^6_10]: https://www.studocu.com/in/document/suman-ramesh-tulsiani-technical-campus/microprocessor/project-abstract-guideline-key-elements-template/138061304


---

# I need latest reference research papers from the year 2023 onwards on this topic

Here are solid **2023+ research references** that are directly relevant to your project’s theme: shipyard block allocation/scheduling, metaheuristics, disruption-aware industrial optimization, and solver design.

***

## Shipyard Block Assignment \& Spatial Planning

- **A matheuristic algorithm for block assignment problem in long-term production planning in the shipbuilding industry**
*Lee, Kim, Kim – 2023, Computers \& Industrial Engineering*
    - Tackles long-term shipyard block assignment using **matheuristics** (MIP + heuristic), exactly in your domain.
    - Good reference for modeling, objective design, and hybrid exact–heuristic strategies.
    - Link: ScienceDirect. [^7_1]
- **Study of the Block Assembly Scheduling Problem in Shipbuilding using Exact Methods and Metaheuristic Algorithms**
*Javier Pernas Álvarez – Doctoral thesis, 2026*
    - Models block assembly scheduling as a **flexible job-shop with assemblies (FJSP-A)** and compares MILP, CP, GA, and DE on real shipyard cases.
    - Shows when exact CP beats metaheuristics and when metaheuristics are competitive under resource and time limits—perfect for your “portfolio of solvers” idea.
    - Link: public thesis PDF (Navarra). [^7_2]
- **Comparison of exact methods and metaheuristics to solve the flexible Job-Shop assembly problem in frigate shipbuilding**
*2026, Production Planning \& Control*
    - Extends FJSP-A to a frigate shipyard, compares strengthened CP, MILP variants, and adapted GA/DE metaheuristics under capacity constraints.
    - Gives a modern benchmark-style comparison and guidance on solver choice in complex shipyard scheduling.
    - Link: Taylor \& Francis. [^7_3]

***

## Transporter Scheduling \& Shipyard Logistics

- **A hybrid genetic algorithm for the optimal transporter management plan in a shipyard**
*2023, Journal of Computer Information*
    - Optimizes transporter allocation and operation sequences for block transport; uses GA + local search.
    - Reports significant reductions in number of transporters and total working time compared to Multi-Start and plain GA—good for your logistics/resource side.
    - Link: KCI portal. [^7_4]
- **Enhancing shipyard transportation efficiency through digital twin and hybrid optimization (block transportation scheduling)**
*2024, PLOS ONE*
    - Uses a **digital twin of shipyard transportation** plus hybrid optimization to handle uncertainty (road restrictions, irregular blocks, multi-vehicle routing).
    - Surveys and builds on multiple metaheuristic approaches for block transportation scheduling; very useful for disruption modeling and simulation ideas.
    - Link: PMC (open access). [^7_5]

***

## Block Flow Line \& Dual Resource Constraints

- **Scheduling optimization of ship plane block flow line considering dual resource constraints**
*2024, Scientific Reports (Nature portfolio)*
    - Models a ship plane block flow line with dual resource constraints and proposes an improved **Grey Wolf Optimization (IGWO)** metaheuristic.
    - Achieves measurable reductions in manufacturing time and improved efficiency vs GA and basic GWO, with a detailed MILP model + metaheuristic design.
    - Good reference for multi-resource constraints and modern metaheuristic tweaks.
    - Link: Nature Scientific Reports. [^7_6]

***

## General Metaheuristics \& Industrial Optimization Context (Optional but Useful)

These are not shipyard-specific but can strengthen your literature review on metaheuristics and NP-hard industrial optimization with real-time constraints:

- **Efficient multi-objective metaheuristic algorithm for sustainable harvest planning problem**
*2023, Computers \& Operations Research*
    - A modern multi-objective metaheuristic in a large-scale, resource-constrained planning setting; useful for framing your multi-objective trade-offs (quality vs stability vs cost).
    - Cited in the shipyard transportation metaheuristic survey as an example of advanced multi-objective design. [^7_5]
- **Real-time Trading System based on Selections of Potentially Profitable, Uncorrelated, and Balanced Stocks by NP-hard Combinatorial Optimization**
*2023, IEEE Access*
    - Uses NP-hard combinatorial optimization on an embedded Ising machine to meet strict latency constraints in live trading.
    - Shows how to design and evaluate an **optimization system under real-time decision deadlines**, very relevant to your time-budgeted solver portfolio angle.
    - Link: arXiv / IEEE Access. [^7_7]

***

## How To Use These In Your Project

- **Modeling references:**
    - Use Lee et al. (2023) and Pernas Álvarez (2026) for how they model block assignment and FJSP-A with realistic constraints, objectives, and industrial assumptions. [^7_1][^7_2]
- **Solver portfolio \& hybrid methods:**
    - Use the CP vs MILP vs GA/DE comparisons (Pernas, 2026; frigate FJSP-A, 2026) to justify why you run multiple solver types and do algorithm selection instead of one ALNS. [^7_2][^7_3]
- **Transport/disruption angle:**
    - Use the 2023/2024 transporter and digital twin papers to motivate dynamic events, uncertain constraints, and the need for frequent replanning and robust schedules. [^7_4][^7_5]
- **Metaheuristic design:**
    - Use the IGWO and multi-objective metaheuristic papers to position your ALNS choices and any advanced operators within the modern metaheuristic literature. [^7_6][^7_5]

If you tell me which subtopic you want to emphasize most (spatial layout, assembly scheduling, transporter/yard logistics, or solver portfolios/metaheuristics), I can pull 3–5 more very specific 2023–2026 references for that slice and help you structure a proper related-work section.
<span style="display:none">[^7_10][^7_11][^7_12][^7_13][^7_14][^7_15][^7_8][^7_9]</span>

<div align="center">⁂</div>

[^7_1]: https://www.sciencedirect.com/science/article/abs/pii/S0360835223006277

[^7_2]: https://observatorio-investigacion.unavarra.es/documentos/6723d2f9065ca34059b1ac39?lang=eu

[^7_3]: https://www.tandfonline.com/doi/full/10.1080/17445302.2025.2611325

[^7_4]: https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART003028406

[^7_5]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10903895/

[^7_6]: https://www.nature.com/articles/s41598-024-80785-5

[^7_7]: http://arxiv.org/abs/2307.06339

[^7_8]: https://www.tandfonline.com/doi/full/10.1080/09537280802474941

[^7_9]: https://www.vliz.be/imisdocs/publications/ocrd/279248.pdf

[^7_10]: https://onlinelibrary.wiley.com/doi/10.1155/2019/2615154

[^7_11]: https://arxiv.org/abs/2103.01123

[^7_12]: http://www.tandfonline.com/doi/abs/10.1080/00207543.2011.639816

[^7_13]: https://onlinelibrary.wiley.com/doi/10.1155/2017/1923646

[^7_14]: https://pdfs.semanticscholar.org/60d4/901f9d854a03783cd54f9210c808bea5b23e.pdf

[^7_15]: https://neurips.cc/virtual/2023/74412


---

# see now I have a major project review 1, so what we have to do now is present a ppt, we will be taking entire ownership of copied stuff here, while publishing online we can cite properly, firstly these people dont know anything about metaheuristics, so that is a headache in itself to explain everything from scratch to them, the terms the problem statement and our solution...

this is a sample pdf of another project, so it gives us a rough idea of the format to follow, also we will be needing to answer critical questions like why metaheuristics is best for this ... y not normal math solvers, also y not some ai deep neural model

You can absolutely turn this into a strong review‑1 PPT: focus on **story + intuition**, then defend metaheuristics vs exact solvers vs deep learning with a few crisp, evidence-backed arguments. You don’t need them to “know OR” to appreciate why your choice makes sense.

***

## Suggested Slide Flow For Review‑1

Use this structure; you can keep it lean (8–10 slides):

1. **Title \& Team**
2. **Real-World Motivation**
3. **Problem Statement in Simple Terms**
4. **Why This Problem Is Hard**
5. **Solution Overview (Metaheuristic-based System)**
6. **Why Metaheuristics (vs. Exact Math Solvers)**
7. **Why Not Just Deep Learning / “AI Model”**
8. **Current Progress \& Next Milestones**

***

## How To Explain The Problem

On slides 2–3, avoid OR jargon:

- “We are solving a **giant Tetris-like planning problem** in a shipyard: hundreds of heavy blocks must be placed in limited space and time, using limited cranes and transporters.”
- “Each block has a **size, location, due date, and process steps**, and we must avoid collisions, overload, and delays.”
- “A bad plan means cranes waiting, transporters doing extra trips, and ship deliveries getting delayed; a good plan saves **time, space, and cost**.”

Recent shipyard research and the LG CNS challenge describe these tasks exactly as complex spatial and scheduling optimization problems, combining block placement and assembly scheduling in constrained yards.[^8_1][^8_2][^8_3][^8_4]

***

## How To Explain Metaheuristics From Scratch

Treat this as a “search in a huge space” story, not as buzzwords:

> “Imagine this yard-planning problem as a puzzle with **astronomically many possible plans**. We cannot try them all.
> A **heuristic** is a rule that quickly gives us a decent plan.
> A **metaheuristic** is a smart strategy that keeps improving that plan by exploring and refining many alternatives, without checking every possibility.”

Points you can say:

- Metaheuristics are **general-purpose search strategies** for hard optimization problems (variants of local search, genetic algorithms, tabu search, simulated annealing, ALNS, etc.).[^8_5][^8_6][^8_7][^8_8]
- They don’t guarantee the mathematically optimal answer, but they often find **near‑optimal solutions quickly** for large NP‑hard problems like industrial scheduling and job-shop.[^8_9][^8_10][^8_11][^8_5]
- They’re widely used when exact methods are too slow or rigid, especially in scheduling and manufacturing.[^8_10][^8_8][^8_11][^8_9]

One sentence for your slide:

> “Metaheuristics are **smart search strategies** that trade a tiny bit of optimality for a huge gain in **speed and flexibility**, which is exactly what we need in large, real‑world planning problems.”

***

## Why Metaheuristics vs Normal Math Solvers

“Normal math solvers” = exact methods (MILP, branch-and-bound, CP, etc.). Your audience can understand this as:

### 1. Problem size and NP‑hardness

- Shipyard block assembly and flexible job-shop variants are formally **NP‑hard**, meaning the worst-case time explodes with instance size; exact methods are often impractical on large industrial instances.[^8_8][^8_11][^8_2][^8_3][^8_9][^8_10]
- Recent work in FJSSP and shipyard scheduling explicitly says metaheuristics are “the best choice” in practice for large instances because exact methods can’t finish fast enough.[^8_11][^8_2][^8_3][^8_9][^8_10]

Talking point:

> “Exact solvers can prove the best plan on small toy yards, but **our yard scale and constraints make exact search explode**. Metaheuristics are designed precisely for these NP‑hard, large‑instance cases.”

### 2. Trade‑off: optimality vs time

- Exact algorithms guarantee optimality but **can be too slow or resource‑hungry** in realistic large instances; metaheuristics intentionally sacrifice the guarantee for **near‑optimal solutions in practical time**.[^8_12][^8_7][^8_13][^8_5][^8_8]
- Modern surveys on job-shop and shipyard scheduling emphasize that metaheuristics strike a **better balance between solution quality and computation time** for large industrial problems.[^8_2][^8_3][^8_4][^8_11]

One concise slide statement:

> “Exact methods give a certificate of optimality, but may take hours or days—or simply fail—for large shipyards.
> Our goal is **‘good enough, fast enough, every day’**, not ‘mathematically perfect once’.”

### 3. Flexibility and industrial realism

- Exact methods often need clean mathematical formulations (linear constraints, neat objective); metaheuristics can ingest messy, **black‑box constraints**, simulation outputs, and multiple objectives more flexibly.[^8_7][^8_14][^8_13][^8_5][^8_8]
- Hybrid “matheuristic” work in shipyards explicitly combines CP or MIP for subproblems with metaheuristics for global layout, exactly the pattern you’re following.[^8_14][^8_13][^8_15][^8_1][^8_2]

Talking point:

> “In the real yard, constraints change and some effects are only visible through simulation. Metaheuristics can **work directly with simulation feedback and custom penalty functions**, while exact methods struggle with non‑linear and black‑box behavior.”

***

## Why Not Just Use a Deep Neural Model

Your faculty will probably think “AI = deep nets”. You need to gently explain why this is the wrong tool for this stage.

### 1. Data requirements and labels

- Deep neural networks are strong when you have **lots of labeled data** (images, text, historical decisions) and want to learn a pattern or prediction. They are not inherently designed to spit out full discrete schedules for unseen combinatorial instances purely from first principles.[^8_16]
- Shipyard-level “good plan vs bad plan” labels are scarce, and each instance is complex; you don’t have thousands of supervised examples of optimal layouts and schedules.[^8_4][^8_17]

Talking point:

> “Deep models learn from many past examples. For our yard, we **don’t have thousands of labeled optimal plans** spanning all future configurations, so a pure supervised approach is unrealistic.”

### 2. Combinatorial optimization vs pattern recognition

- There is a research area “neural combinatorial optimization”, but lecture notes still show that neural methods often fall short of classical metaheuristics like Ant Colony or advanced local search on larger instances (e.g., TSP over 100 cities).[^8_16]
- For our NP‑hard combinatorial schedule, we need **guaranteed feasibility** and strong search over discrete structures, which metaheuristics and hybrid OR methods are currently better suited for.[^8_13][^8_5][^8_7]

Slide-friendly line:

> “Deep learning is excellent at **recognizing patterns**; our core challenge is **searching a massive discrete space under strict constraints**. Today, metaheuristics and OR hybrids are more reliable for that.”

### 3. Explanation and control

- Metaheuristic solutions are easier to **explain and debug**: you can show which moves were made, which constraints matter, and how objectives change.
- Deep models can be opaque; when a plan violates subtle constraints, explaining “why the network did this” is difficult and risky in industrial settings.

Talking point:

> “In a shipyard or factory, planners must trust and understand the plan. Metaheuristic-based optimization gives us **transparent knobs and traceable decisions**, which is vital in safety‑critical environments.”

***

## Q\&A Cheat Sheet (Short Answers You Can Use)

**Q: Why metaheuristics instead of normal math solvers?**
> Because our problem is a **large NP‑hard industrial scheduling and layout problem**. Exact methods can prove optimality but become too slow or unreliable at realistic scale. Metaheuristics are specifically designed to give **near‑optimal, feasible solutions in practical time**, and they are widely used in manufacturing and job‑shop scheduling for this reason.[^8_9][^8_10][^8_5][^8_8][^8_11]

**Q: So are metaheuristics “approximate” or “low quality”?**
> They are approximate, but modern designs routinely reach **very high solution quality**, often matching or beating exact methods under tight time limits on large instances. Recent shipyard and FJSSP studies show metaheuristics and hybrids outperform pure exact models when the instances and constraints reflect real production complexity.[^8_3][^8_11][^8_1][^8_2][^8_4]

**Q: Why not use a deep neural network or some AI model?**
> Deep neural networks shine with **large labeled datasets and pattern recognition problems**. Our core problem is **search and decision‑making in a huge discrete space with strict constraints and limited labeled plans**. Current neural combinatorial optimization methods are promising, but they still struggle at scale and don’t offer the robustness and interpretability we need for shipyard‑level planning. Metaheuristics are a more mature and suitable choice today.[^8_5][^8_7][^8_13][^8_16]

**Q: Will you completely ignore exact/CP/MIP methods?**
> No—we use them where they are strongest: **small subproblems, checking feasibility, and benchmarking**. Our design follows modern “matheuristic” practice: exact methods for local or smaller subproblems, metaheuristics for global, large, dynamic decisions.[^8_14][^8_13][^8_1][^8_2]

***

If you want, next step I can sketch **slide‑by‑slide bullet content** (including one diagram to explain metaheuristics visually) so you can drop it straight into PowerPoint before your review.
<span style="display:none">[^8_18][^8_19][^8_20][^8_21][^8_22]</span>

<div align="center">⁂</div>

[^8_1]: https://www.sciencedirect.com/science/article/abs/pii/S0360835223006277

[^8_2]: https://observatorio-investigacion.unavarra.es/documentos/6723d2f9065ca34059b1ac39?lang=eu

[^8_3]: https://www.tandfonline.com/doi/full/10.1080/17445302.2025.2611325

[^8_4]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10903895/

[^8_5]: https://www.egr.msu.edu/~kdeb/papers/c2016029.pdf

[^8_6]: https://en.wikipedia.org/wiki/Metaheuristic

[^8_7]: http://www.scholarpedia.org/article/Metaheuristics

[^8_8]: https://zeus.inf.ucv.cl/~bcrawford/DiplomadoIA_2021/Cap1_Metaheuristics_Talbi.pdf

[^8_9]: https://espace.etsmtl.ca/id/eprint/2788/1/ALZIDANI_Mahmoud.pdf

[^8_10]: https://scispace.com/pdf/a-metaheuristic-compendium-for-scheduling-problems-59trqd4zuk.pdf

[^8_11]: https://ph02.tci-thaijo.org/index.php/mijet/article/view/254023

[^8_12]: https://towardsdatascience.com/exact-algorithm-or-heuristic-20d59d7fb359/

[^8_13]: https://hal.science/hal-01299565/document

[^8_14]: https://citeseerx.ist.psu.edu/document?repid=rep1\&type=pdf\&doi=c31233681fe257a940292cd58ae8e7097695ca77

[^8_15]: https://pdfs.semanticscholar.org/60d4/901f9d854a03783cd54f9210c808bea5b23e.pdf

[^8_16]: https://opencourse.inf.ed.ac.uk/sites/default/files/2024/lect09p.pdf

[^8_17]: https://www.nature.com/articles/s41598-024-80785-5

[^8_18]: DOC-20260819-WA0000.pdf

[^8_19]: https://fenix.tecnico.ulisboa.pt/downloadFile/395139478937/Resumo André Guerreiro.pdf

[^8_20]: https://digitalcommons.odu.edu/cgi/viewcontent.cgi?article=1119\&context=emse_fac_pubs

[^8_21]: https://americaspg.com/public/article/download/3414

[^8_22]: https://arxiv.org/html/2505.18278v1


---

# how about reinforcement learning  as a solution approach

also tell me about
neural combinatorial optimization
also if the problem with neural based approaches is the dataset with labels, cant we make this a prior step by giving the metaheuristic solutions to neural based solutions if they might perform better?
the explainability is a great point
after I am clear on all this lets start making the ppt

Short answer: **RL and neural combinatorial optimization are very cool and very active areas**, but for *this* major project they are best treated as **secondary / experimental components**, not the main solution—unless you’re ready to sink a lot of time into model engineering with a real risk that performance is still worse than your current metaheuristic/OR stack.

I’ll break it into:

- Reinforcement learning as an approach here
- What “neural combinatorial optimization” actually is
- Whether you can train neural models using metaheuristic solutions as labels
- How to position all this in your PPT (why you *considered* them but chose metaheuristics)

***

## Reinforcement Learning (RL) as a Solution Approach

**Idea:**
Formulate the shipyard planning problem as a Markov Decision Process (MDP):

- State = current yard layout, unfinished blocks, resource states, time
- Action = place/move a block, schedule a task, pick a crane/route
- Reward = negative cost (late penalties, movement cost, collisions, instability)

Train an RL agent to construct schedules or layouts step by step to maximize cumulative reward.

**Pros (conceptually):**

- RL can **learn heuristics automatically** instead of you hand-designing all rules. Many recent works use RL to learn construction heuristics for TSP, VRP, scheduling, etc.[^9_1][^9_2][^9_3][^9_4]
- Deep RL + attention/GNN can exploit graph structure and learn policies that generalize across instances.[^9_5][^9_3][^9_6]
- RL4CO and related libraries provide standard environments and baselines for RL in combinatorial problems (routing, packing, scheduling).[^9_4]

**Cons (practical for you):**

- RL for combinatorial optimization is **still research-level**, not plug-and-play; survey papers stress that RL methods often underperform strong classical heuristics or exact solvers on larger, realistic instances.[^9_7][^9_8][^9_1]
- Training deep RL for a complex industrial schedule requires **many episodes**, reward engineering, careful exploration control, and sometimes curriculum learning—time consuming and fragile.[^9_9][^9_2][^9_3][^9_1]
- You must still guarantee **feasibility** (no illegal placements, no collided blocks, no impossible resource assignments). RL policies can easily propose invalid actions unless you wrap them in heavy constraint-checking logic.
- For a single major project with limited time, spending most of your energy wrestling with RL stability and reward shaping can leave you with weaker results than your metaheuristic baseline.

So in PPT terms:

> “Reinforcement learning is promising for learning heuristics in large combinatorial problems, and recent surveys show strong progress—but **for industrial-scale NP‑hard scheduling, state-of-the-art RL still often falls short of classical heuristics and metaheuristics**, especially when trained under limited data and time budgets. For this major project, we prioritize robust metaheuristics and hybrid OR methods and treat RL/NCO as future work or a secondary experiment.”[^9_8][^9_1][^9_7][^9_4]

***

## Neural Combinatorial Optimization (NCO)

**Definition:**
NCO is the field of using **neural networks to learn heuristics** for combinatorial optimization problems—routing, packing, scheduling, etc. A typical pattern:

- Use a GNN / Transformer / pointer network to **encode the instance** (graph, items, jobs).
- Output either a sequence of decisions (construct a solution) or a score over possible moves (guide local search).
- Train using supervised learning from strong solvers, or reinforcement learning with rewards from solution quality.[^9_3][^9_10][^9_11]

Examples \& findings:

- Kool et al. (ICLR 2019) showed that attention-based models can learn decent heuristics for vehicle routing problems, trained by RL.[^9_11]
- Many modern works (DeepACO, COMPASS, Meta-SAGE, BQ-NCO, etc.) try to improve classical heuristics with neural guidance or learned policies. A GitHub repository (COPZoo) lists 2023 NCO papers across routing, packing, and other COPs.[^9_10]
- A 2023/2024 evaluation study asks **“How good is neural combinatorial optimization?”** and finds that NCO methods still often **fall short of classical solvers** (strong OR/metaheuristic baselines) on TSP and related problems in nearly all aspects (quality, robustness, scaling).[^9_7]

Key takeaway:

> NCO is **super interesting** but currently **complements** strong OR/metaheuristic solvers instead of replacing them; for an industrial‑scale shipyard problem, you would likely use NCO as a learned heuristic or parameter controller, with metaheuristics and CP/MIP doing the heavy lifting.

***

## Using Metaheuristic Solutions as Labels (Teacher–Student)

Your idea: “if neural approaches struggle because of labeled data, can we generate labels with our metaheuristics and then train a neural model that might perform better?”

Conceptually yes, and people already do variants of this:

- Train models to imitate strong solvers: exact MIP/CP solutions on small instances or state-of-the-art heuristics.[^9_10][^9_11]
- Use teacher–student setups: metaheuristics or exact solvers generate “good” solutions, neural models learn to approximate their decisions faster.
- This can give **fast inference heuristics** for repeated similar instances (e.g., daily logistics, recurrent routing tasks).

But there are caveats:

1. **Ceiling set by the teacher**
    - If your labels come from your metaheuristic, the neural model usually cannot systematically beat the teacher; at best, it can match quality faster or generalize to similar instances.[^9_11][^9_7][^9_10]
    - So the value is productivity (speed, automation) rather than better optimization quality.
2. **Training cost vs project scope**
    - Generating a large labeled dataset (~thousands of instances with good solutions) takes **compute time**; training GNN/Transformer models takes more.
    - For a single B.Tech major project, this can spike complexity without clearly improving your final measurable results over a well-tuned ALNS+CP hybrid.
3. **Engineering overhead**
    - You’ll need data pipelines, model training, hyperparameter search, and evaluation; plus the optimization system itself.
    - Given your timeline, splitting attention between “build a strong solver platform” and “train NCO models” can dilute both.
4. **Explainability \& trust**
    - Even if you train on metaheuristic outputs, the neural model remains more opaque.
    - For faculty and reviewers, it’s much easier to defend:
“We used **transparent metaheuristics and exact subsolvers** with clear operators and constraints, plus proper evaluation,”
than
“We trained a black‑box network to imitate some solver outputs.”

So a good PPT stance:

> “We could generate training data from our metaheuristic solver and train neural models (NCO) to approximate its decisions. This is an active research direction and can yield fast heuristics. However, recent systematic evaluations show that neural CO still generally underperforms strong classical solvers on large complex instances, and the training overhead is significant. For a reliable, explainable, and time‑bounded major project, we focus on metaheuristics + OR as the primary solution, and frame RL/NCO as future extensions.”[^9_3][^9_7][^9_10][^9_11]

***

## How To Use RL/NCO in Your Story Without Overcommitting

For your major project PPT, you want to show **you know about RL/NCO** and chose metaheuristics for principled reasons:

1. **Background slide: advanced solution approaches considered**
    - Bullet RL and NCO, cite at least one survey and RL4CO / COPZoo.
    - State that these methods are promising but still emerging and require heavy training infrastructure.[^9_2][^9_1][^9_4][^9_8][^9_3][^9_10][^9_11]
2. **Design decision slide: why metaheuristics + OR now?**
    - Problem is large, NP‑hard and industrial (shipyard block scheduling and layout).[^9_12][^9_13][^9_14][^9_15]
    - Metaheuristics + CP/MIP have **decades of literature and strong performance** on similar shipyard and job-shop problems.[^9_13][^9_14][^9_16][^9_12]
    - RL/NCO are exciting but **still often behind classical solvers** and significantly increase engineering load.[^9_8][^9_7][^9_3][^9_11]
    - Metaheuristics give you **transparent, controllable behavior** and are easier to explain and trust in an industrial context.
3. **Future work slide**
    - “Learned heuristics / RL policy to guide destroy/repair operators or parameter tuning”
    - “Investigate NCO approaches using our solver outputs as teacher signals for faster approximate decision policies.”

This gives you credit for being aware of cutting‑edge methods, but keeps the project focused on something you can absolutely deliver: a strong, explainable metaheuristic/OR‑based platform.

***

If you’re okay with this framing, next step I’ll propose a **slide‑by‑slide outline** including:

- One simple diagram for metaheuristic search
- One small box comparing “Exact vs Metaheuristic vs RL/NCO”
- Short phrases you can directly paste into PPT so you don’t have to rephrase everything under time pressure.
<span style="display:none">[^9_17][^9_18][^9_19][^9_20]</span>

<div align="center">⁂</div>

[^9_1]: https://arxiv.org/abs/2003.03600

[^9_2]: https://www.sciopen.com/article/10.13568/j.cnki.651094.651316.2023.02.02.0001?issn=2096-7675

[^9_3]: https://openreview.net/pdf?id=HduK51xNtS

[^9_4]: https://arxiv.org/abs/2306.17100

[^9_5]: https://arxiv.org/abs/2008.12248

[^9_6]: https://openreview.net/notes/edits/attachment?id=RZHmcHjBF8\&name=pdf

[^9_7]: https://www.semanticscholar.org/paper/Reinforcement-Learning-for-Combinatorial-A-Survey-Mazyavkina-Sviridov/5646b7e555fc7768db1e3e9a792b59a6553b1d7e

[^9_8]: https://link.springer.com/article/10.1007/s10462-024-11045-1

[^9_9]: https://www.sciencedirect.com/science/article/abs/pii/S0305054821001660

[^9_10]: https://github.com/dongjinkun/COPZoo

[^9_11]: https://ar5iv.labs.arxiv.org/html/2402.04915v1

[^9_12]: https://www.sciencedirect.com/science/article/abs/pii/S0360835223006277

[^9_13]: https://observatorio-investigacion.unavarra.es/documentos/6723d2f9065ca34059b1ac39?lang=eu

[^9_14]: https://www.tandfonline.com/doi/full/10.1080/17445302.2025.2611325

[^9_15]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10903895/

[^9_16]: https://ph02.tci-thaijo.org/index.php/mijet/article/view/254023

[^9_17]: http://jglobal.jst.go.jp/en/public/202302286159195209

[^9_18]: https://theses.hal.science/tel-04353766v1/file/These_GRINSZTAJN_Nathan.pdf

[^9_19]: https://openreview.net/forum?id=HduK51xNtS

[^9_20]: https://pubmed.ncbi.nlm.nih.gov/41022953/


---

# i dont even need to mention all that framing stuff, they dont have that much technical depth... but isnt rl a neural network only but trained in that manner with rewards penalties and stuff?

so by stating training a neural network using metaheuristics I meant it can be used to train a rl model, and deploy that that will keep improving rather than just placing a metaheuristic or just rl right this was the point basically... basically for deployment woudnt it be a better choice?
we wouldnt be doing this for major project that is for sure, but for my general understanding
our stuff for ppt is till before all my queries, that structure looked pretty decent , but we might have to take them through something like this
Kool et al. (ICLR 2019) showed that attention-based models can learn decent heuristics for vehicle routing problems, trained by RL.[ar5iv.labs.arxiv](https://ar5iv.labs.arxiv.org/html/2402.04915v1)
Many modern works (DeepACO, COMPASS, Meta-SAGE, BQ-NCO, etc.) try to improve classical heuristics with neural guidance or learned policies. A GitHub repository (COPZoo) lists 2023 NCO papers across routing, packing, and other COPs.[github](https://github.com/dongjinkun/COPZoo)
A 2023/2024 evaluation study asks “How good is neural combinatorial optimization?” and finds that NCO methods still often fall short of classical solvers (strong OR/metaheuristic baselines) on TSP and related problems in nearly all aspects (quality, robustness, scaling).

they want to see how research on this problem has evolved over ages, and y mine is the best thing we are trying...

also for or tools these are somethings we discovered during the competition
On Tier C instances ($N \ge 300$), invoking OR-Tools CP-SAT even for initialization consumed over $45\text{s} - 55\text{s}$ of the $60.0\text{s}$ budget, leaving zero time for local search repair and triggering server $SIGKILL$ timeouts.

What Was the Drawback of Replacing OR-Tools with Pure-Python Metaheuristics?
Loss of Exact Global Optimality Guarantees:
OR-Tools CP-SAT provides provable lower bounds and exact global optima for small sub-problems. Replacing it with pure-Python ALNS metaheuristics means we rely on stochastic local search, which finds near-optimal approximations rather than mathematical proofs of optimality.
Sensitivity to Neighborhood Search Tuning:
Pure-Python metaheuristics depend heavily on operator heuristic design (destroy/repair strategies) and bandit parameters ($C, \lambda$). If operator weights or candidate horizons are improperly set, the search can temporarily stall in local optima.

few of the below is not entirely accurate since i made changes later on too, but this is just for context about what is going on latest on our personal code...
Below is the complete end-to-end technical layout of the engine.
[ Problem JSON Input ]
│
▼
[ Tier Scale Classification ]
┌────────────────────────────┼────────────────────────────┐
│                            │                            │
▼                            ▼                            ▼
Tier A (N ≤ 150)             Tier B (150 < N ≤ 250)       Tier C (N > 250)
Legacy ALNS + Std SA         UCB1 Bandit ALNS            Macro-Fusion ALNS
│                            │                            │
└────────────────────────────┼────────────────────────────┘
│
▼
[ Constructive Seeding Engine: SAWCRI-U ]
│
▼
[ Fast Geometry Engine (AABB + touches()) ]
│
▼
[ ALNS Optimization Loop (Monotonic Clock) ]
├── Destroy: Slack-Shift / Worst-Tardiness
└── Repair : Bounded Slack-Pack / Regret-2
│
▼
[ Feasibility Checker \& Solution Exporter ]

1. Problem Formulation \& Objective Function
The solver solves a 3D spatial-temporal bin packing problem across $M$ rectangular shipyard bays over time $t \in [0, T]$, minimizing the weighted sum:

$$
\text{Objective} = w_1 \cdot Z_1 + w_2 \cdot Z_2 + w_3 \cdot Z_3
$$

Unweighted Tardiness ($Z_1$):

$$
Z_1 = \sum_{i=1}^N \max(0.0, \text{exit\_time}_i - \text{due\_date}_i)
$$

Bay Workload Imbalance ($Z_2$):

$$
Z_2 = \lfloor \max_{j_1 \ne j_2} \vert{}u_{j_1} \cdot L_{j_1} - u_{j_2} \cdot L_{j_2}\vert{} \rfloor \quad \text{where } u_j = \frac{\text{avg\_bay\_area}}{\text{width}_j \cdot \text{height}_j}
$$

Bay Preference Deviation ($Z_3$):

$$
Z_3 = \sum_{i=1}^N \left(\max_j(\text{pref}_{i,j}) - \text{pref}_{i, b_i}\right)
$$

2. Tier-Based Scale Adaptive Routing
Tier A ($N \le 150$ — Tracks P1, P2):
High-throughput single-block ALNS with Standard Simulated Annealing (SA) acceptance. Executes thousands of iterations within $60\text{s}$.
Tier B ($150 < N \le 250$ — Tracks P3, P4):
UCB1 Bandit ALNS. Dynamically balances exploration and exploitation across operator pools.
Tier C ($N > 250$ — Tracks P5, P6):
Macro-Fusion ALNS: Aggregates spatially/temporally adjacent small blocks into composite macro-polygons before spatial placement, reducing problem dimension from $N > 320$ down to $N' \le 150$.
3. Constructive Seeding Engine (SAWCRI-U)
Initial feasible solution generation uses Unweighted SAWCRI (Slack-Adjusted Weighted Critical Ratio Index), aligned with portal ground truth:

$$
\text{RankingScore}_i = \text{CR}_i \cdot \text{SlackAdj}_i
$$

Critical Ratio ($\text{CR}_i$): $\frac{\text{due\_date}_i - R_i}{P_i}$
Slack Adjustment ($\text{SlackAdj}_i$): $1.0 + \max\left(0.0, \frac{D_i - \text{current\_time}}{P_i}\right)^{-1}$
Blocks are placed into bays in descending order of bay preference $\text{pref}_{i, b}$.
4. Fast Geometry Engine (AABB + C-Backend Boolean Predicates)
The primary computational bottleneck in 3D packing is spatial collision detection. Our engine achieves a $2\times - 3\times$ speedup using a three-tier predicate hierarchy:
Polygon Reference Translation Alignment:
Aligned to ref_x, ref_y = layers[0][0] (first vertex of the first layer) to match the official portal utils.py ground truth.
Axis-Aligned Bounding Box (AABB) Fast-Reject Filter:
Pre-computes 2D bounding boxes $(x_{\min}, y_{\min}, x_{\max}, y_{\max})$ for every block orientation.
Checks bounding box overlap in $O(1)$ time:

$$
\text{Overlap} \iff (x_{\min}^A < x_{\max}^B \land x_{\min}^B < x_{\max}^A \land y_{\min}^A < y_{\max}^B \land y_{\min}^B < y_{\max}^A)
$$

Rejects $>90\%$ of non-colliding candidate positions before invoking Shapely.
Prepared Boolean touches() Filter:
Replaces expensive Shapely polygon intersection area calculations (intersection().area > 0) with Shapely's C-backend boolean predicate not prep_poly.touches(candidate_poly).
ShapeCacher Immutable Geometry Memoization:
Memoizes polygon vertex structures keyed on (block_id, orient_idx).
5. ALNS Destroy \& Repair Operator Portfolio
A. Destroy Operators
Slack-Shift Destroy:
Identifies non-tardy, large blocks occupying early prime real estate and calculates a waste score:

$$
\text{ShiftScore}_i = S_i^{\text{residual}} \cdot L_i \cdot \left(\text{EarlyBias}_i\right)^\omega
$$

Tardy blocks ($S_i^{\text{residual}} \le 0$) are explicitly protected from removal to preserve their early slots.
Worst Tardiness Destroy: Rips blocks contributing highest $Z_1$ penalty.
Random Slice \& Spatial Neighborhood Destroy: Rips contiguous spatial-temporal clusters.
B. Bounded Slack-Pack Repair (Monotonic Safety Valve)
Reinserts removed blocks in tightest-slack-first order with randomized delay:

$$
\delta_i \sim U\left(\{0, 1, \dots, \lfloor \mu \cdot S_i^{\text{budget}} \rfloor\}\right) \quad \text{where } \mu = 0.75
$$

$$
\tau_i = R_i + \delta_i \quad \text{(earliest allowed entry time)}
$$

Safety Valve Fallback: If no feasible slot exists at $\tau_i$, the repair automatically retries with $\tau_i = R_i$ (earliest feasible entry). This guarantees that Slack-Pack repair is mathematically bounded by the naive greedy baseline in the worst case.
6. UCB1 Multi-Armed Bandit \& Memory Decay
Operator pairs $(d, r)$ are selected dynamically in Tier B/C using the Upper Confidence Bound (UCB1) formula:

$$
\text{Score}_k = Q_k + C \cdot \sqrt{\frac{2 \ln N(t)}{n_k}}
$$

Reward Memory Decay ($\lambda = 0.95$): Operator performance is tracked using exponential decay to prioritize recent search quality:

$$
Q_k^{(t)} = \lambda Q_k^{(t-1)} + (1 - \lambda) \cdot \text{Reward}
$$

Optimistic Seeding: Unpulled or newly registered arms are seeded with the median reward of active arms, triggering immediate exploration within the short $60\text{s}$ time window.
7. Time Management \& Safety Architecture
Absolute Monotonic Clock: All timing logic uses time.monotonic() instead of time.time() to prevent system epoch clock drift or thread starvation stalls.
Dynamic Safety Reserves: Enforces a hard stop at $t_{\text{elapsed}} = T_{\text{limit}} - T_{\text{reserve}}$ (where $T_{\text{reserve}} = 10.0\text{s}$ for Tier C), guaranteeing that the solver halts search iterations, un-fuses macro-structures, and exports a valid solution before the server's $60.0\text{s}$ $SIGKILL$ deadline.

You’re right that a lot of this is “too much” for your panel; for the PPT we’ll keep it simple. But for your own understanding, it’s worth being precise about what RL / NCO actually are and how they relate to your metaheuristics.

***

## Is RL “just a neural network with rewards”?

Not exactly.

**Reinforcement Learning (RL)** is a *framework* where:

- An **agent** interacts with an environment in discrete steps.
- At each step, it sees a **state**, chooses an **action**, and gets a **reward**.
- The goal is to learn a **policy** that maximizes long-term cumulative reward.

Neural networks are **one kind of function approximator** RL can use:

- They can approximate the policy (mapping state → action), value function (state → expected return), or Q-function (state–action → value).
- But RL can also be tabular (Q-table), linear function approximation, etc.; neural nets are popular because they handle large/continuous state spaces.[^10_1][^10_2][^10_3]

So:

> RL is the *learning paradigm*; neural networks are one tool inside it.
> “Deep RL” = RL where the policy/value is implemented as a neural net.

In combinatorial optimization, many methods use **graph neural networks or attention** to represent the instance and then an RL objective to train the policy that constructs or modifies a solution.[^10_3][^10_4][^10_5]

***

## Neural Combinatorial Optimization (NCO) – What Is It?

NCO = using **neural models to learn heuristics for combinatorial problems** like TSP, VRP, packing, scheduling.

Typical pattern:

- Input: a graph or set (cities, blocks, jobs, machines).
- Neural encoder: GNN / Transformer / pointer network to embed the instance.
- Policy head: outputs a probability over next decision (e.g., next node in a route, next job to schedule).
- Training:
    - **RL-style**: reward = negative cost of constructed solution.
    - or **supervised/imitation**: learn to copy strong solver outputs.

Examples and current status:

- Kool et al. (ICLR 2019) showed attention-based models trained by RL can learn decent heuristics for vehicle routing problems.[^10_6]
- Frameworks like RL4CO give standard environments and baselines for RL/NCO across routing, scheduling, etc.[^10_7]
- COPZoo collects recent NCO papers and implementations across TSP, VRP, knapsack, etc.[^10_8]
- Recent evaluation studies find that **NCO methods often still underperform strong classical OR/metaheuristic baselines** on TSP-like problems, especially on large instances and tough benchmarks.[^10_9]

So NCO is promising, but right now it’s more like “learned heuristics that *complement* OR/metaheuristics” than “drop-in replacement for well-tuned ALNS/CP/MIP” on big industrial problems.

***

## Can We Train an RL / NCO Model Using Metaheuristic Solutions as “Labels”?

Conceptually yes, and people do this in several ways:

### 1. Supervised imitation

You treat your metaheuristic or exact solver as a **teacher**:

- Generate many instances + corresponding good solutions.
- Extract sequences of decisions (e.g., insertion order, destruction/repair choices).
- Train a neural policy to imitate those sequences.

This gives you:

- Fast inference: model outputs decisions in one forward pass.
- Potentially smoother generalization across similar instances.

But:

- The model’s **ceiling is roughly the teacher’s quality**; it won’t magically beat your ALNS unless it finds new structure the teacher missed.[^10_6][^10_8][^10_9]
- You need a *lot* of instances and solutions; generating them is compute-expensive for a complex shipyard problem.


### 2. Offline RL / “batch RL”

Use solver outputs as a dataset of trajectories:

- States = intermediate partial plans.
- Actions = solver moves.
- Rewards = objective improvement.

Offline RL then learns a policy from this fixed dataset. This is closer to “training RL on metaheuristic experience”.

Similar pros/cons:

- Pros: the policy can pick up “good patterns” without interacting with the environment initially.
- Cons: quality limited by data; offline RL is hard to stabilize and can extrapolate badly outside the dataset.[^10_10][^10_1][^10_3]


### 3. Hybrid: neural guidance for metaheuristics

Instead of replacing ALNS, you can:

- Use a neural model to **score candidate moves** or blocks (e.g., which blocks to destroy, which bay to try first).
- Let ALNS still enforce feasibility and acceptance criteria.

This is the most realistic “advanced direction”: you keep your solver core (destroy/repair, UCB1 bandit, geometry engine) and maybe replace some hand-crafted scoring functions with learned ones.

***

## Would RL/NCO Be Better for Deployment Than Pure Metaheuristics?

Not automatically. It depends on what you care about:

### Advantages of an RL/NCO-based deployment

- **Fast decisions at inference time**: once trained, a neural policy can propose actions in milliseconds, which is good if you need many decisions per second on repeated similar instances.[^10_3][^10_7]
- **Adaptivity**: in principle, the policy can keep training or be fine-tuned as new data arrives, adapting to new distributions.
- **Automation of heuristic design**: you’re not manually tuning every operator; the model learns patterns.


### Disadvantages / risks

- **Training cost and complexity**: RL/NCO is engineering-heavy—training infrastructure, hyperparameter search, reward design, stability issues.[^10_2][^10_11][^10_1][^10_3]
- **Performance vs strong OR/metaheuristics**: current surveys and benchmarks show that for many canonical problems, NCO/RL **still often lag behind tuned classical solvers** in quality, robustness, and scaling.[^10_9][^10_3]
- **Feasibility and safety**: metaheuristics and CP/MIP give you explicit constraint-handling; RL policies need extra layers to guarantee no invalid action. In industrial settings, deterministic and explainable planners are preferred.
- **Explainability**: a metaheuristic with clear destroy/repair operators, UCB1 scoring, and geometry rules is much easier to explain to engineers than a black-box neural policy.

For *your* use case (industrial-ish planning, relatively tight time budgets, safety constraints):

> A well-engineered **metaheuristic + OR hybrid (your current engine)** is actually a very strong deployment approach. RL/NCO might be an *extra* layer (e.g., learned scoring), but they are not obviously “better” today, especially under limited data and strict reliability requirements.

That’s why, for the major project, we keep RL/NCO as **future work**, not the core.

***

## Connecting This To Your Engine (So You Can Talk Confidently)

Your current design already looks like something a good OR/NCO paper would describe:

- **Tier-based routing**: A/B/C tiers based on $N$ (problem size) with different ALNS flavors (standard SA, UCB1 bandit ALNS, macro-fusion ALNS).
- **Constructive seeding (SAWCRI-U)**: critical-ratio + slack-based ranking—basically a learned-looking heuristic but designed analytically.
- **Fast geometry engine**: AABB pruning, touches() predicates, memoization for speed—this is solving the *hard part* of spatial packing.
- **Operator portfolio**: destroy operators (Slack-Shift, worst tardiness, neighborhood), bounded Slack-Pack repair with safety fallback—classic ALNS design but quite tailored.
- **Bandit-based operator selection (UCB1 + decay)**: this is already a *data-driven adaptation* mechanism.
- **Time management \& safety reserves**: monotonic clock, reserved time to avoid SIGKILL—shows you understand real system constraints.

In many NCO works, the neural model tries to **replace or guide** exactly these pieces. You already have:

- A strong hand-crafted heuristic engine.
- Data: logs of operator performance and timing.
- Clear separation of phases (constructive → geometry → ALNS loop → feasibility/export).

So if in future you want to explore RL/NCO:

- You’d inject a neural policy or RL agent into **operator selection, block ranking, or spatial candidate scoring**, not the whole pipeline.
- Your metaheuristic + OR stack remains the backbone; RL/NCO act as “smart assistants” rather than the boss.

***

## For PPT / Faculty: What You Actually Need

For your panel, we will NOT go this deep. The important pieces they should get:

- The problem: large industrial planning, spatial + temporal + resource constraints.
- The challenge: NP‑hard, exact solvers (like OR-Tools CP-SAT) blow most of the time budget on big instances, leaving no room for repair and causing timeouts.[^10_12][^10_13][^10_14][^10_15]
- The solution: tiered, adaptive metaheuristic engine (ALNS + smart seeding + geometry + bandit operator selection) that gives **feasible, high-quality solutions within strict time limits**.
- Why metaheuristics \& OR, not “just AI”: they’re proven for these problems, faster at scale, and more explainable.

Since you said the earlier PPT structure looked decent, next step I can:

- Lay out **slide titles and bullet points** tailored to your engine (Tier A/B/C, SAWCRI-U, geometry engine, ALNS operators), and
- Add 1–2 simple, non-threatening lines on “advanced approaches (RL/NCO) – considered for future work, but not chosen for the current major project”.

You won’t need to mention Kool et al. or COPZoo by name in the review unless you want to show off; but we can keep a backup “Research evolution” slide where you briefly say:

> “Modern research also explores neural and RL-based heuristics (neural combinatorial optimization), but systematic studies show these still often lag behind strong OR/metaheuristic solvers on large instances, so we prioritize robust, explainable techniques and treat neural methods as future extensions.”[^10_8][^10_3][^10_6][^10_9]

If you’re ready, I’ll now draft that PPT outline slide-by-slide around your current engine.

<div align="center">⁂</div>

[^10_1]: https://arxiv.org/abs/2003.03600

[^10_2]: https://www.sciopen.com/article/10.13568/j.cnki.651094.651316.2023.02.02.0001?issn=2096-7675

[^10_3]: https://link.springer.com/article/10.1007/s10462-024-11045-1

[^10_4]: https://openreview.net/pdf?id=HduK51xNtS

[^10_5]: https://openreview.net/notes/edits/attachment?id=RZHmcHjBF8\&name=pdf

[^10_6]: https://ar5iv.labs.arxiv.org/html/2402.04915v1

[^10_7]: https://arxiv.org/abs/2306.17100

[^10_8]: https://github.com/dongjinkun/COPZoo

[^10_9]: https://www.semanticscholar.org/paper/Reinforcement-Learning-for-Combinatorial-A-Survey-Mazyavkina-Sviridov/5646b7e555fc7768db1e3e9a792b59a6553b1d7e

[^10_10]: https://theses.hal.science/tel-04353766v1/file/These_GRINSZTAJN_Nathan.pdf

[^10_11]: https://www.sciencedirect.com/science/article/abs/pii/S0305054821001660

[^10_12]: https://towardsdatascience.com/exact-algorithm-or-heuristic-20d59d7fb359/

[^10_13]: https://www.sciencedirect.com/science/article/abs/pii/S0360835223006277

[^10_14]: https://observatorio-investigacion.unavarra.es/documentos/6723d2f9065ca34059b1ac39?lang=eu

[^10_15]: https://www.tandfonline.com/doi/full/10.1080/17445302.2025.2611325


---

```
# <q>You won’t need to mention Kool et al. or COPZoo by name in the review unless you want to show off; but we can keep a backup “Research evolution” slide where you briefly say:“Modern research also explores neural and RL-based heuristics (neural combinatorial optimization), but systematic studies show these still often lag behind strong OR/metaheuristic solvers on large instances, so we prioritize robust, explainable techniques and treat neural methods as future extensions.”</q> draft the entire ppt content 
```

and yeah i need to show off alotttt, so we need to mention the paper names and dates and stuff... that is something they pay attention to

Below is a **complete Review–1 PPT script** that follows the sample’s format—title, introduction, motivation, problem statement, objectives, literature survey, research gap, methodology/architecture, current status, conclusion. The sample itself is a 12-page deck with that same high-level flow, so this will feel familiar to your reviewers while being far more technically serious.[^11_1]

**Important presentation rule:** do not claim that the entire current competition solver is your final major-project implementation. Say:
> “We have developed and validated an initial ALNS prototype during the LG CNS Optimization Grand Challenge. Our major project extends this foundation into a systematic, adaptive optimization framework.”

Also, do not say “we copied the finalist code” or imply ownership of it. For this Review–1 deck, use only **your current implementation and publicly cited research**. Any future open-source solver must be credited as a baseline.

***

# Slide 1 — Title Slide

## **ForgeOpt: Adaptive Metaheuristic Optimization for Shipyard Block Allocation and Scheduling**

**Major Project – Review 1**

**Presented by:**

- Your Name — Roll Number
- Team Member Name — Roll Number

**Project ID:** [PID]
**Under the Guidance of:** [Supervisor Name]
**Department of Computer Science and Engineering**
**[College Name]**
**August 2026**

### Say this

> Our project addresses a real industrial planning problem from shipbuilding: deciding where and when hundreds of large ship blocks should be stored and moved under strict space, time, and operational constraints. We build an adaptive optimization engine that produces high-quality feasible plans within a fixed time limit.

***

# Slide 2 — Introduction

## **Introduction: The Grand Shipyard Puzzle**

- Shipbuilding involves handling hundreds of large, irregular, heavy blocks.
- Every block must be assigned to:
    - A **yard bay/location**
    - An **entry time and exit time**
    - A valid **orientation**
- Blocks must not overlap while occupying the same bay and time period.
- Decisions are coupled across **space**, **time**, and **yard workload**.
- This creates a large-scale **spatial-temporal combinatorial optimization** problem.


### Visual

Draw a simple diagram:

```text
Block data                Planning decisions                Objective
──────────                ──────────────────                ─────────
Shape / size        →     Bay assignment              →     Low delay
Release date              Position + orientation            Balanced bays
Due date                  Entry / exit time                 High preference
Bay preference            Movement plan                     Feasible layout
```


### Say this

> Think of it as industrial 4D Tetris. We are not only packing shapes into space; we are also deciding when each shape occupies that space. A position that is valid today may become invalid tomorrow when another block arrives.

The OGC problem is based on shipyard block spatial allocation and movement, where layout and temporal scheduling are tightly coupled.[^11_2][^11_3]

***

# Slide 3 — Motivation

## **Why Does This Matter?**

- Shipyard space is limited, while block sizes and schedules vary significantly.
- Poor placement decisions lead to:
    - Delayed block delivery
    - Excessive relocation and handling
    - Uneven workload across bays
    - Low utilization of expensive yard space
- A feasible plan must be found **quickly**, not after hours of computation.
- Industrial planning is dynamic: schedules, priorities, and resources can change.


### Key message box

> The practical goal is not “theoretical perfection after unlimited time.”
> The goal is a **high-quality, feasible plan before the operational deadline.**

### Say this

> In a real yard, planners need a decision in minutes or seconds. A mathematically optimal answer that arrives too late has no operational value. This is why runtime is itself a first-class constraint in our project.

A 2024 shipyard digital-twin study similarly motivates real-time schedule adjustment using changing block, location, and transporter status.[^11_4]

***

# Slide 4 — Problem Statement

## **Problem Statement**

Given:

- $N$ ship blocks with irregular 2D footprints
- $M$ rectangular shipyard bays
- For each block:
    - Release time
    - Required processing/occupancy duration
    - Due date
    - Allowed orientations
    - Bay preferences

Determine:

- Which bay $b_i$ each block is assigned to
- Its spatial placement $(x_i, y_i)$
- Its orientation $o_i$
- Its entry and exit time $(t_i^{in}, t_i^{out})$

Subject to:

- No spatial overlap between simultaneously active blocks
- Placement must remain within bay boundaries
- Release-time and processing-time constraints
- Time and memory limits of the solving environment


### Say this

> The solver must find one consistent answer to all of these choices together. Choosing the best bay without considering time can cause overlap later; choosing the best time without considering geometry can make the block impossible to place.

***

# Slide 5 — Optimization Objectives

## **What Does “Best Plan” Mean?**

Our objective balances three operational goals:

$$
\text{Minimize } Z = w_1 Z_1 + w_2 Z_2 + w_3 Z_3
$$


| Component | Meaning | Operational Impact |
| :-- | :-- | :-- |
| $Z_1$ | Total tardiness | Reduces late block completion |
| $Z_2$ | Bay workload imbalance | Avoids overloading one bay while others are underused |
| $Z_3$ | Bay-preference deviation | Places blocks in more suitable locations |

### Tardiness

$$
Z_1 = \sum_{i=1}^{N} \max(0, exit_i - due_i)
$$

### Explain simply

- If a block exits after its due date, it contributes a delay penalty.
- If one bay becomes too crowded while another stays idle, the workload imbalance increases.
- If a block is assigned to a less preferred bay, the preference-deviation cost increases.


### Say this

> We are optimizing a trade-off. The best plan is not necessarily the plan with the earliest completion of one block—it is the plan that minimizes the total operational cost across the whole yard.

***

# Slide 6 — Why Is This Hard?

## **Why Cannot We Enumerate All Plans?**

- Each block can have many candidate:
    - Bays
    - Positions
    - Orientations
    - Start times
- A decision for one block restricts choices for many future blocks.
- The problem combines:
    - **Packing**: where can a shape fit?
    - **Scheduling**: when can it occupy that space?
    - **Assignment**: which bay is suitable?
- The number of feasible combinations grows explosively with $N$.
- This class of planning/scheduling problems is **NP-hard**.


### Visual

```text
For one block:
Bay × position × orientation × start time

For N blocks:
(Bay × position × orientation × time)^N
```


### Say this

> We cannot test every possible full plan. Even if every block had only ten choices, 300 blocks would create $10^{300}$ possible combinations. Instead, we need an intelligent search process that explores promising plans quickly.

Recent shipbuilding work models closely related block assembly scheduling as a constrained flexible job-shop problem and highlights the difficulty created by scale, buffer capacity, deadlines, and real industrial constraints.[^11_5]

***

# Slide 7 — Evolution of Research

## **Research Evolution: From Rules to Adaptive Optimization**

| Period | Representative Direction | Limitation |
| :-- | :-- | :-- |
| Early work | Rule-based dispatching and heuristics | Fast, but can get trapped in weak local plans |
| 2011–2017 | Simulation + spatial optimization; GA-based scheduling | Better planning, but limited adaptability and scale |
| 2023 | Matheuristics for shipbuilding block assignment | Strong hybrid modeling, but exact components can become expensive |
| 2024 | Digital twins for dynamic shipyard transportation scheduling | Handles operational feedback but focuses mainly on transport |
| 2023–2025 | RL / Neural Combinatorial Optimization | Promising learned heuristics; training, feasibility, and scaling remain hard |
| Our direction | Adaptive ALNS with scale-aware routing, fast geometry, and operator learning | Focused on quality under strict time budgets |

### Papers to write on the slide

- **Lee, Kim \& Kim (2023)** — *A Matheuristic Algorithm for Block Assignment Problem in Long-Term Production Planning in the Shipbuilding Industry*
- **Sun, Liang \& Chang (2024)** — *Enhancing Shipyard Transportation Efficiency Through Dynamic Scheduling Using Digital Twin Technology*
- **Mazyavkina et al. (2021)** — *Reinforcement Learning for Combinatorial Optimization: A Survey*
- **Kool, van Hoof \& Welling (2019)** — *Attention, Learn to Solve Routing Problems!*
- **Chung, Lee \& Tsang (2025)** — *Neural Combinatorial Optimization with Reinforcement Learning in Industrial Engineering: A Survey*


### Say this

> Research has moved from manually designed planning rules to hybrid optimization, digital twins, and now learning-assisted solvers. We are not ignoring modern AI. We studied RL and neural combinatorial optimization, but we selected a more reliable and explainable approach for this problem’s strict feasibility and runtime requirements.

The 2023 shipbuilding matheuristic paper targets long-term block assignment; the 2024 digital-twin work uses dynamic state feedback for shipyard transport scheduling. RL/NCO surveys document learned approaches for routing, bin packing, assignment, scheduling, and planning.[^11_6][^11_7][^11_8][^11_4]

***

# Slide 8 — Why Not Only Exact OR Solvers?

## **Why Not Solve Everything Using CP-SAT / MILP?**

### Exact solvers are valuable

- Constraint Programming (CP-SAT), Mixed Integer Linear Programming (MILP), and branch-and-bound can:
    - Prove optimality for small instances
    - Produce lower bounds
    - Guarantee constraint satisfaction
- We use them as important **baselines** and for smaller/local subproblems.


### But they do not fit every large, time-limited instance

During our competition experiments:

- On large Tier-C instances with $N \ge 300$, CP-SAT initialization consumed approximately **45–55 seconds** of a **60-second total budget**.
- This left little or no time for subsequent improvement or repair.
- Some runs reached the server’s hard timeout and were terminated.


### Bottom line

> Exact solvers are best when the instance is small enough or when an optimality proof is required.
> Our use case requires a **feasible, high-quality plan under a hard deadline** for large instances.

### Say this carefully

> This does not mean CP-SAT is bad. CP-SAT is mathematically stronger for small instances. The limitation is that the global search becomes expensive when spatial packing, scheduling, and hundreds of blocks are combined under a 60-second deadline.

This is consistent with recent shipbuilding research that compares CP, MILP, GA, and DE under real constraints rather than assuming that one method dominates all instance sizes.[^11_5]

***

# Slide 9 — Why Metaheuristics?

## **Why Adaptive Large Neighborhood Search?**

### Heuristic vs metaheuristic

- A **heuristic** uses one rule to quickly make a reasonable decision.
- A **metaheuristic** is a higher-level search strategy that repeatedly improves a candidate solution by exploring alternatives.


### Why ALNS?

ALNS repeatedly performs:

```text
Current feasible plan
        ↓
Destroy a selected part of the plan
        ↓
Repair / reinsert it more intelligently
        ↓
Accept improvement or useful diversification
        ↓
Update operator performance
        ↓
Repeat until deadline
```


### Advantages for our problem

- Works well with complex, custom constraints.
- Produces feasible solutions quickly.
- Supports multiple objectives and penalty functions.
- Can escape local optima by changing several decisions at once.
- Naturally supports adaptive operator selection.
- Gives transparent, inspectable decisions.


### Say this

> Ordinary local search changes one decision at a time and can get stuck. ALNS can temporarily remove a group of conflicting or tardy blocks, then rebuild that section of the plan in a better way. That is why it is suited to tightly coupled packing-and-scheduling problems.

A recent review of job-shop scheduling characterizes metaheuristics as useful for balancing solution quality and computational cost in large NP-hard scheduling problems, while emphasizing hybrid and adaptive approaches as active research directions.[^11_9]

***

# Slide 10 — Why Not Deep Learning or RL as Core?

## **Advanced AI Approaches Considered**

### Neural Combinatorial Optimization (NCO)

- Uses neural networks—often Transformers, attention models, or GNNs—to learn solution-construction heuristics.
- Can be trained by:
    - Supervised imitation of high-quality solver solutions
    - Reinforcement learning using reward/penalty signals


### Reinforcement Learning (RL)

- State: current yard layout, active blocks, deadlines, and available bays
- Action: choose placement, timing, or next operator
- Reward: lower tardiness, lower imbalance, higher feasibility


### Why not make it the core solver now?

| Criterion | Metaheuristic ALNS | Deep RL / NCO |
| :-- | :-- | :-- |
| Needs labeled training data | No | Often yes, or expensive interaction-based training |
| Feasibility control | Explicit constraints and repair | Requires masking/repair layers |
| Explainability | Clear operators and objective changes | More opaque policy decisions |
| Training cost | None beyond search runs | High; needs many training episodes |
| Robustness for a new industrial instance | Strong with custom constraints | May suffer under distribution shift |
| Current project fit | High | Future extension |

### Strong closing statement

> RL/NCO are promising research directions, not “wrong” approaches.
> For this major project, we prioritize **reliable feasibility, explainability, and deadline-aware optimization**. RL/NCO can later guide operator selection or candidate scoring.

### Say this

> RL is not simply another neural network. It is a learning framework where a policy receives rewards and penalties from repeated interaction. Deep RL uses neural networks inside that framework. We can later train a model from solver traces, but a learned model must still be constrained and validated against our metaheuristic baseline.

Kool, van Hoof, and Welling’s 2019 work demonstrated attention-based RL for routing; RL4CO provides an open benchmark framework for RL on combinatorial optimization; the 2025 NCO-RL survey describes the field’s potential and unresolved practical challenges.[^11_7][^11_8][^11_10]

***

# Slide 11 — Research Gap

## **Research Gap Identified**

Existing work typically focuses on one of the following:

- Static block assignment or long-term production planning
- Transporter scheduling
- Exact optimization for smaller or decomposed planning problems
- Single metaheuristic strategies
- Neural/RL solution construction in standard benchmark settings


### Gap

There is limited emphasis on an **adaptive, deadline-aware, scale-sensitive solver architecture** that combines:

- Spatial-temporal block allocation
- Fast geometry validation
- Dynamic selection of search operators
- Different optimization strategies for different instance sizes
- Guaranteed solution export before a strict time limit


### Our contribution

> ForgeOpt develops an adaptive ALNS framework that routes instances by scale, uses fast geometric feasibility checks, and dynamically chooses search behavior to preserve solution quality within a fixed runtime budget.

### Say this

> Our contribution is not just “we applied ALNS.” We make the solver operationally aware: it changes search behavior by instance scale, protects feasibility, and reserves time to return a valid solution rather than being killed by the execution server.

The closest recent studies either emphasize block-assignment matheuristics, flexible job-shop optimization, or dynamic transporter scheduling; their scope differs from a time-budgeted adaptive spatial-temporal allocation engine.[^11_4][^11_6][^11_5]

***

# Slide 12 — Proposed Solution Architecture

## **ForgeOpt: Adaptive Optimization Engine**

```text
                 Problem JSON Input
                         │
                         ▼
          Instance Analysis & Tier Classification
                         │
        ┌────────────────┼─────────────────┐
        ▼                ▼                 ▼
  Tier A: N ≤ 150  Tier B: 151–250    Tier C: N > 250
  Standard ALNS    Bandit ALNS        Macro-Fusion ALNS
        └────────────────┼─────────────────┘
                         ▼
      SAWCRI-U Constructive Feasible Seeding
                         ▼
  Fast Geometry Engine: AABB + Polygon Predicates
                         ▼
         ALNS Destroy–Repair Optimization Loop
                         ▼
     Feasibility Validation & Solution Export
```


### One-line explanation per block

- **Tier classification:** selects a strategy appropriate for the problem size.
- **Constructive seeding:** creates a good feasible starting plan.
- **Geometry engine:** rejects impossible placements cheaply before expensive checks.
- **ALNS loop:** improves solution quality until time expires.
- **Validation/export:** ensures the final returned plan is valid.


### Say this

> The key engineering decision is that one solver policy does not fit every scale. Small instances allow deeper search. Large instances need more aggressive dimension reduction and stricter time management.

***

# Slide 13 — Scale-Adaptive Solver Design

## **Tier-Based Adaptive Routing**

| Tier | Instance Size | Strategy | Main Rationale |
| :-- | --: | :-- | :-- |
| Tier A | $N \le 150$ | Standard ALNS + Simulated Annealing | Enough time for many fine-grained improvements |
| Tier B | $150 < N \le 250$ | UCB1 Bandit ALNS | Learns which destroy–repair operator pairs work best |
| Tier C | $N > 250$ | Macro-Fusion ALNS | Reduces effective problem size before placement |

### Tier A — Deep search

- Thousands of iterations possible.
- Uses Simulated Annealing acceptance to avoid getting stuck in a poor local optimum.


### Tier B — Adaptive search

- Uses a UCB1 multi-armed bandit to balance:
    - **Exploration** of operators not yet tested enough
    - **Exploitation** of operators that are performing well


### Tier C — Scale control

- Spatially/temporally adjacent small blocks are grouped into macro-structures.
- This reduces effective search dimension before optimization.


### Say this

> In Tier B, the solver does not permanently assume that one operator is best. It observes recent rewards and automatically shifts computational effort toward operators that improve the solution.

***

# Slide 14 — Constructive Seeding and Feasibility

## **Constructive Seeding: Build a Good First Plan**

### SAWCRI-U priority logic

Blocks are prioritized using urgency and slack:

$$
\text{Priority}_i = \text{CriticalRatio}_i \times \text{SlackAdjustment}_i
$$

Where:

$$
\text{CriticalRatio}_i =
\frac{due_i - release_i}{processing_i}
$$

### Intuition

- A block with **little remaining slack** is urgent.
- A block with a nearer due date should be considered earlier.
- Bay preference helps choose more suitable initial locations.


### Feasibility rules

Every placement must satisfy:

- It fits completely inside a bay.
- It does not overlap another active block.
- Its time interval respects release and processing requirements.
- Its selected orientation is valid.


### Say this

> Seeding matters because ALNS is much stronger when it starts from a feasible and sensible solution. Instead of placing blocks randomly, we give priority to blocks whose remaining scheduling freedom is low.

***

# Slide 15 — Fast Geometry Engine

## **Fast Geometry: Why Speed Matters**

Spatial collision checking is a major bottleneck.

### Three-stage feasibility filtering

```text
Candidate placement
       │
       ▼
1. AABB bounding-box test ── reject obvious non-candidates in O(1)
       │
       ▼
2. Prepared polygon predicate ── fast C-backed geometric check
       │
       ▼
3. Exact geometry validation ── only when required
```


### Key optimizations

- **AABB fast-reject:** bounding boxes discard most impossible comparisons immediately.
- **Prepared polygon predicates:** reduce repeated geometry computation.
- **Immutable geometry cache:** reuse precomputed shape/orientation data.
- Candidate placement is not tested against every block blindly; only **time-overlapping** and relevant candidates are checked.


### Current observation

- Our optimized geometry pipeline achieved roughly **2×–3× speedup** in collision evaluation during solver experiments.


### Say this

> A good optimization algorithm can still fail if feasibility checks are slow. We improved the geometry layer because every ALNS iteration evaluates many possible placements. Cutting a small cost from each check produces a large total gain.

***

# Slide 16 — ALNS Operators and Learning

## **Adaptive Destroy–Repair Search**

### Destroy operators: decide what to reconsider

- **Worst-Tardiness Destroy:** removes blocks contributing most to delivery delay.
- **Slack-Shift Destroy:** frees early high-value locations currently used by low-urgency blocks.
- **Random Slice Destroy:** provides diversification.
- **Spatial-Neighborhood Destroy:** removes conflicting nearby blocks together.


### Repair operators: rebuild intelligently

- **Bounded Slack-Pack Repair:** reinserts urgent blocks first while trying delayed candidate positions within a controlled slack budget.
- **Regret-based repair:** prioritizes blocks that would have few good alternatives if postponed.


### UCB1 operator selection

$$
\text{Score}_k = Q_k +
C \sqrt{\frac{2 \ln N(t)}{n_k}}
$$

- $Q_k$: recent reward of operator pair $k$
- $n_k$: how often the pair has been used
- $N(t)$: total operator selections


### Plain-language explanation

> The solver learns which “remove-and-rebuild” strategies are helping the current instance, but it still occasionally tests alternatives so it does not get stuck using a once-good strategy forever.

***

# Slide 17 — Time Safety and Reliability

## **Deadline-Aware Optimization**

### Challenge

Competition/server environments enforce a hard execution deadline.

### Our time-safety design

- Uses a **monotonic clock** for reliable elapsed-time measurement.
- Ends optimization before the hard limit.
- Preserves time for:
    - Final feasibility validation
    - Macro-structure expansion, where applicable
    - Correct solution export
- Returns the best known feasible incumbent plan.

```text
Search phase ──────────────┐
                            ├── hard stop before server deadline
Validation + export ────────┘
```


### Why it matters

> A solver that finds a great solution but misses the deadline receives no usable outcome. Our engine is designed to return a valid plan reliably before termination.

### Say this

> This is an engineering contribution, not just a competition trick. Real optimization services must be deadline-safe. The system has to degrade gracefully: if it cannot improve further, it still exports the best feasible solution it has.

***

# Slide 18 — Current Progress

## **Current Progress**

### Completed

- Understood and formalized the spatial-temporal block-allocation problem.
- Built a feasible solution construction pipeline.
- Implemented ALNS destroy–repair framework.
- Implemented tier-based routing for small, medium, and large instances.
- Added UCB1 adaptive operator selection for medium/large instances.
- Optimized geometric collision detection using AABB filtering and cached polygons.
- Added monotonic-clock runtime management and safe solution export.
- Participated in the LG CNS Optimization Grand Challenge 2026:
    - Achieved **global rank 260**
    - Competed against **958 teams**
    - Top 40 advanced to the next phase


### Honest framing

> The competition prototype validated that the problem, constraints, and runtime limits are real. The major project will convert this solver foundation into a thoroughly evaluated and documented optimization system.

### Say this

> Our ranking is not the final contribution. The key learning was identifying what breaks at scale: initialization cost, geometry overhead, operator design, and deadline management. These findings directly shape the proposed system.

The competition was reported as drawing 958 teams globally, and the organizers state that finalist code and reports will be released openly after the competition.[^11_11][^11_12][^11_13]

***

# Slide 19 — Proposed Future Work

## **Major Project Roadmap**

### Phase 1 — Solver Validation

- Build a reproducible benchmark suite.
- Compare:
    - Greedy constructive baseline
    - Standard ALNS
    - Tiered adaptive ALNS
    - CP-SAT / exact baseline on smaller instances
- Measure feasibility, objective value, runtime, and stability.


### Phase 2 — Dynamic Replanning

- Introduce disruptions:
    - New block arrival
    - Changed due date
    - Changed block dimensions
    - Bay closure / reduced capacity
- Use warm-start repair instead of always rebuilding from scratch.


### Phase 3 — Systemization

- Build an API-based optimization service.
- Log solver metrics and traces.
- Add visual layout/timeline dashboard.
- Package deployment using Docker; later evaluate cloud/Kubernetes deployment.


### Phase 4 — Advanced Research Extension

- Use solver logs to explore:
    - Learned operator selection
    - RL-guided destroy/repair
    - Neural candidate scoring
- Retain explicit feasibility validation and ALNS as the trusted backbone.


### Say this

> We will first prove the current design rigorously. Only after we have strong baselines and reproducible results will we explore learned guidance. That order protects us from adding AI just for terminology.

***

# Slide 20 — Evaluation Metrics

## **How Will We Prove It Works?**

| Metric | What it measures |
| :-- | :-- |
| Feasibility rate | Percentage of valid plans produced |
| Weighted objective value | Total cost: tardiness + imbalance + preference deviation |
| Total tardiness | On-time operational performance |
| Solve time | Ability to meet deadline |
| Best-so-far curve | Improvement quality over time |
| Stability | How much a plan changes after a disruption |
| Variance across seeds | Robustness of stochastic search |
| Timeout / export success | Reliability under strict runtime limits |

### Experimental principles

- Same instance set for all methods.
- Fixed runtime budgets.
- Multiple random seeds for stochastic approaches.
- Separate development and held-out evaluation scenarios.
- Report failures honestly, not only the best run.


### Say this

> We will not claim success from one lucky run. Metaheuristics are stochastic, so fair evaluation requires multiple seeds, fixed time budgets, and transparent reporting of both strengths and failure modes.

***

# Slide 21 — Expected Outcome

## **Expected Outcome**

ForgeOpt will provide:

- A high-quality, deadline-aware optimizer for shipyard block allocation.
- An adaptive ALNS engine with scale-aware search policies.
- Faster spatial feasibility evaluation for irregular block layouts.
- A reproducible experimental benchmark for comparing solver strategies.
- A foundation for dynamic replanning and future ML/RL guidance.
- A practical demonstration of how modern operations research, algorithms, and systems engineering solve industrial planning problems.


### Final project statement

> ForgeOpt transforms a one-time static planning challenge into an adaptive optimization framework designed for **feasibility, quality, explainability, and strict operational deadlines**.

***

# Slide 22 — Conclusion

## **Conclusion**

- Shipyard block allocation is a large, coupled spatial-temporal optimization problem.
- Exact solvers remain important, but can be impractical for large instances under strict time limits.
- Metaheuristics provide high-quality feasible solutions quickly and flexibly.
- Our proposed system combines:
    - Intelligent constructive seeding
    - Fast geometry validation
    - ALNS destroy–repair search
    - Adaptive operator selection
    - Tier-based scale handling
    - Deadline-safe solution export
- RL and neural combinatorial optimization are promising future extensions, but explainable metaheuristic optimization is the most reliable core for the current system.

***

# Slide 23 — References

## **Selected References**

Use small text, two columns if necessary.

1. J. Lee, B.-I. Kim, and S. H. Kim, “A Matheuristic Algorithm for Block Assignment Problem in Long-Term Production Planning in the Shipbuilding Industry,” *Computers \& Industrial Engineering*, 2023.[^11_6]
2. M. Sun, C. Liang, and D. Chang, “Enhancing Shipyard Transportation Efficiency Through Dynamic Scheduling Using Digital Twin Technology,” *PLOS ONE*, vol. 19, no. 2, 2024.[^11_4]
3. J. Pernas Álvarez, “Study of the Block Assembly Scheduling Problem in Shipbuilding Using Exact Methods and Metaheuristic Algorithms,” Doctoral Thesis, 2024.[^11_5]
4. N. Mazyavkina et al., “Reinforcement Learning for Combinatorial Optimization: A Survey,” *Computers \& Operations Research*, 2021.[^11_8]
5. W. Kool, H. van Hoof, and M. Welling, “Attention, Learn to Solve Routing Problems!,” *International Conference on Learning Representations (ICLR)*, 2019.[^11_8]
6. K. T. Chung, C. K. M. Lee, and Y. P. Tsang, “Neural Combinatorial Optimization with Reinforcement Learning in Industrial Engineering: A Survey,” *Artificial Intelligence Review*, 2025.[^11_7]
7. D. K. J. et al., “RL4CO: An Extensive Reinforcement Learning for Combinatorial Optimization Benchmark,” 2023/2025.[^11_10]
8. “Optimization Grand Challenge 2026: The Grand Shipyard Puzzle,” LG CNS / KIIE, 2026.[^11_12][^11_13]

***

# Slide 24 — Thank You

## **Thank You**

### Questions?

**ForgeOpt**
*Adaptive Metaheuristic Optimization for Shipyard Block Allocation and Scheduling*

***

## What To Remove If Time Is Short

For a 10–12 minute review, present:

1. Title
2. Introduction
3. Motivation
4. Problem statement
5. Objectives
6. Why hard
7. Research evolution
8. Why exact vs metaheuristics vs RL/NCO
9. Architecture
10. Key technical novelty
11. Current progress
12. Roadmap
13. Conclusion
14. References / Questions

Keep Slides 13–17 as backup slides for technical questioning.

## Three Q\&A Answers To Memorize

**Why did you not use OR-Tools CP-SAT throughout?**
> We did evaluate it. CP-SAT is excellent for smaller subproblems and optimality proofs, but on large instances with more than 300 blocks it consumed roughly 45–55 seconds of the 60-second budget during initialization alone. Our use case requires a high-quality feasible solution plus time for improvement and safe export, so we use adaptive ALNS as the global engine and treat exact methods as baselines or local components.

**Why is ALNS better than a normal heuristic?**
> A normal heuristic typically follows one fixed rule. ALNS repeatedly removes and reinserts selected groups of blocks, so it can escape local optima. Our implementation also adapts which destroy–repair operator pairs it uses through UCB1 rewards, rather than assuming one operator is always best.

**Why not use a neural network or reinforcement learning?**
> Neural combinatorial optimization and RL are strong emerging research directions, but they require expensive training, large representative instance distributions, careful feasibility handling, and they are less explainable. For our current industrial, deadline-constrained project, a transparent metaheuristic gives us reliable feasibility and measurable performance. We keep learned operator selection or RL guidance as a future extension after establishing robust baselines.
<span style="display:none">[^11_14][^11_15][^11_16][^11_17][^11_18][^11_19][^11_20][^11_21][^11_22]</span>

<div align="center">⁂</div>

[^11_1]: DOC-20260819-WA0000.pdf

[^11_2]: https://www.youtube.com/watch?v=wgHiPFfGe7w

[^11_3]: https://internshala.com/competitions/optimization-grandchallenge-2026-2/

[^11_4]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10903895/

[^11_5]: https://ruc.udc.es/entities/publication/db844226-6f01-48cc-8122-aa4a827aee43

[^11_6]: https://www.sciencedirect.com/science/article/abs/pii/S0360835223006277

[^11_7]: https://www.semanticscholar.org/paper/Neural-combinatorial-optimization-with-learning-in-Chung-Lee/3354059841321a07a6a460c25092f83afeca510b

[^11_8]: https://ar5iv.labs.arxiv.org/html/2003.03600

[^11_9]: https://arxiv.org/abs/2306.17100

[^11_10]: https://dl.acm.org/doi/abs/10.1145/3711896.3737433

[^11_11]: https://news.nate.com/view/20260723n00324

[^11_12]: https://www.morningstar.com/news/pr-newswire/20260609cn77982/lg-cns-hosts-optimization-grand-challenge-2026-to-tackle-real-world-industrial-challenges-using-mathematics

[^11_13]: https://www.blockchain-council.org/career-advice/portfolio-first-tech-hiring-projects-github-proof-resume-interviews/

[^11_14]: https://link.springer.com/article/10.1007/s11831-026-10679-4?error=cookies_not_supported\&code=0181a859-41ca-4954-b8b8-6dd48be9b40b

[^11_15]: https://pmc.ncbi.nlm.nih.gov/articles/PMC12327670/

[^11_16]: https://d-nb.info/1347891137/34

[^11_17]: https://www.sciencedirect.com/science/article/pii/S1110016824010226

[^11_18]: https://www.sciencedirect.com/science/article/abs/pii/S1361920925003888

[^11_19]: https://www.classnk.or.jp/hp/en/hp_pressrelease.aspx?id=11482\&layout=1

[^11_20]: https://www.scieee.com/paper/244713762

[^11_21]: http://www.tandfonline.com/doi/abs/10.1080/00207543.2011.639816

[^11_22]: https://www.vliz.be/imisdocs/publications/ocrd/279248.pdf

