"""
Generate clean, publication-grade academic presentation diagrams for ForgeOpt Part-2 Review:
1. Proposed System Architecture
2. DFD Level 0 (Context Diagram)
3. DFD Level 1 (System Processes)
4. DFD Level 2 (Process 3.0: Blast Radius & ALNS Engine)
5. Use Case Diagram
6. Sequence Diagram (Disruption to Re-planning)
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle

os.makedirs('docs/presentation_assets', exist_ok=True)

# Common styling
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10

def draw_box(ax, x, y, w, h, text, subtext="", bg="#f8fafc", edge="#0284c7", lw=1.5, text_color="#0f172a", boxstyle="round,pad=0.3"):
    bbox = FancyBboxPatch((x, y), w, h, boxstyle=boxstyle, facecolor=bg, edgecolor=edge, linewidth=lw, zorder=3)
    ax.add_patch(bbox)
    if subtext:
        ax.text(x + w/2, y + h*0.62, text, ha='center', va='center', fontsize=10, fontweight='bold', color=text_color, zorder=4)
        ax.text(x + w/2, y + h*0.30, subtext, ha='center', va='center', fontsize=8, color="#475569", zorder=4)
    else:
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=9.5, fontweight='bold', color=text_color, zorder=4)
    return bbox

def draw_arrow(ax, x1, y1, x2, y2, label="", color="#475569", lw=1.5, rad=0.0):
    arrow = FancyArrowPatch((x1, y1), (x2, y2),
                            arrowstyle='-|>',
                            mutation_scale=14,
                            color=color,
                            linewidth=lw,
                            connectionstyle=f"arc3,rad={rad}",
                            zorder=5)
    ax.add_patch(arrow)
    if label:
        mx = (x1 + x2)/2
        my = (y1 + y2)/2 + 0.15
        ax.text(mx, my, label, ha='center', va='center', fontsize=7.5, fontweight='semibold', color=color,
                bbox=dict(boxstyle='square,pad=0.15', facecolor='white', edgecolor='none', alpha=0.9), zorder=6)

# ==============================================================================
# 1. PROPOSED SYSTEM ARCHITECTURE
# ==============================================================================
def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(13, 7.5), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    # Title
    ax.text(6.5, 7.6, "ForgeOpt: Proposed Cloud-Native System Architecture", ha='center', va='center', fontsize=14, fontweight='bold', color="#0f172a")
    
    # Layer Backgrounds
    layers = [
        (0.5, 5.7, 12, 1.6, "#f1f5f9", "#cbd5e1", "1. Presentation & Digital Twin Tier (forgeopt-ui)"),
        (0.5, 3.8, 12, 1.6, "#e0f2fe", "#93c5fd", "2. API Gateway, Event Ingestion & Task Queue Tier (FastAPI, WebSockets, Celery, Redis)"),
        (0.5, 1.7, 12, 1.8, "#fef3c7", "#fde68a", "3. Optimization Engine Tier (forgeopt-core: Blast Radius, Warm-Start ALNS, Geometry Oracle)"),
        (0.5, 0.2, 12, 1.2, "#f0fdf4", "#bbf7d0", "4. Persistence & Observability Tier (PostgreSQL, DuckDB, Prometheus, Grafana)")
    ]
    for lx, ly, lw, lh, lbg, ledge, ltitle in layers:
        bg_rect = FancyBboxPatch((lx, ly), lw, lh, boxstyle="round,pad=0.15", facecolor=lbg, edgecolor=ledge, linewidth=1.2, zorder=1)
        ax.add_patch(bg_rect)
        ax.text(lx + 0.2, ly + lh - 0.22, ltitle, fontsize=8.5, fontweight='bold', color="#334155", zorder=2)

    # Layer 1 Components
    draw_box(ax, 1.0, 5.9, 3.2, 1.0, "Interactive Canvas 2D Twin", "Bay Layouts, Blocks & Obstacles", bg="#ffffff", edge="#0284c7")
    draw_box(ax, 4.9, 5.9, 3.2, 1.0, "Time Scrubber & Gantt Visualizer", "Temporal Scrubbing & Tardy Hatching", bg="#ffffff", edge="#0284c7")
    draw_box(ax, 8.8, 5.9, 3.2, 1.0, "Disruption Injector & Telemetry", "Real-time Crane/Bay Outage Controls", bg="#ffffff", edge="#0284c7")

    # Layer 2 Components
    draw_box(ax, 1.0, 4.0, 3.2, 1.0, "FastAPI REST Gateway", "CRUD Instances, Plans & Jobs", bg="#ffffff", edge="#2563eb")
    draw_box(ax, 4.9, 4.0, 3.2, 1.0, "WebSocket Telemetry Hub", ">=30 FPS Streaming to Digital Twin", bg="#ffffff", edge="#2563eb")
    draw_box(ax, 8.8, 4.0, 3.2, 1.0, "Celery Worker & Redis Broker", "Async Batch Dispatch & Lock State", bg="#ffffff", edge="#2563eb")

    # Layer 3 Components
    draw_box(ax, 0.8, 1.9, 2.6, 1.2, "Disruption Engine", "Schema Parsing\n(ADR-001 Validation)", bg="#ffffff", edge="#d97706")
    draw_box(ax, 3.8, 1.9, 2.6, 1.2, "Blast Radius Calculator", "Transitive Closure &\nConstraint Ripple Pruning", bg="#ffffff", edge="#d97706")
    draw_box(ax, 6.8, 1.9, 2.6, 1.2, "Warm-Start ALNS Solver", "Surgical Repair &\nChurn-Penalized Search", bg="#ffffff", edge="#d97706")
    draw_box(ax, 9.7, 1.9, 2.6, 1.2, "Geometry Oracle Gate", "100% Stage 5 Kinematic &\nCollision Feasibility Guarantee", bg="#ffffff", edge="#d97706")

    # Layer 4 Components
    draw_box(ax, 1.2, 0.35, 2.8, 0.85, "PostgreSQL Database", "Versioned Plan Store & Disruptions", bg="#ffffff", edge="#16a34a")
    draw_box(ax, 4.8, 0.35, 2.8, 0.85, "Redis / DuckDB Cache", "Spatial Shapes & Analytical Parquet", bg="#ffffff", edge="#16a34a")
    draw_box(ax, 8.4, 0.35, 3.6, 0.85, "Prometheus & Grafana", "Latency, Tardiness & Churn Metrics", bg="#ffffff", edge="#16a34a")

    # Arrows between Layers
    draw_arrow(ax, 2.6, 5.9, 2.6, 5.0, "REST API Calls")
    draw_arrow(ax, 6.5, 5.0, 6.5, 5.9, "Live WS Stream")
    draw_arrow(ax, 10.4, 5.9, 10.4, 5.0, "Inject Event")

    draw_arrow(ax, 2.6, 4.0, 2.1, 3.1, "Dispatch Repair")
    draw_arrow(ax, 2.1, 3.1, 3.8, 2.5, "Seeds")
    draw_arrow(ax, 6.4, 2.5, 6.8, 2.5, "Pruned Subgraph")
    draw_arrow(ax, 9.4, 2.5, 9.7, 2.5, "Verify Feasibility")
    
    draw_arrow(ax, 8.1, 3.1, 6.5, 4.0, "Push Solution")
    draw_arrow(ax, 8.1, 1.9, 8.8, 1.2, "Export Metrics")
    draw_arrow(ax, 2.1, 1.9, 2.6, 1.2, "Persist Snapshot")

    plt.tight_layout()
    plt.savefig('docs/presentation_assets/architecture_diagram.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated architecture_diagram.png")

# ==============================================================================
# 2. DATA FLOW DIAGRAM - LEVEL 0 (CONTEXT DIAGRAM)
# ==============================================================================
def create_dfd_level_0():
    fig, ax = plt.subplots(figsize=(11, 6.5), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.5)
    ax.axis('off')
    
    ax.text(5.5, 6.1, "Data Flow Diagram - Level 0 (Context Diagram)", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")

    # Central System Process (Circle / Rounded Box)
    core = FancyBboxPatch((4.0, 2.2), 3.0, 2.0, boxstyle="round,pad=0.3", facecolor="#e0f2fe", edgecolor="#0284c7", linewidth=2.5, zorder=3)
    ax.add_patch(core)
    ax.text(5.5, 3.4, "0.0", ha='center', va='center', fontsize=12, fontweight='bold', color="#0369a1", zorder=4)
    ax.text(5.5, 3.0, "ForgeOpt Platform", ha='center', va='center', fontsize=11, fontweight='bold', color="#0f172a", zorder=4)
    ax.text(5.5, 2.6, "(Disruption-Aware Shipyard\nOptimization & Digital Twin)", ha='center', va='center', fontsize=8, color="#475569", zorder=4)

    # External Entities (Rectangles)
    # 1. Shipyard Operations Planner (Left)
    draw_box(ax, 0.4, 2.3, 2.2, 1.8, "Shipyard Operations\nPlanner / Manager", "(Human Actor)", bg="#f1f5f9", edge="#475569", boxstyle="square,pad=0.2")
    # 2. IoT Sensors / Disruption Simulator (Top)
    draw_box(ax, 4.2, 4.6, 2.6, 1.1, "Disruption Source /\nIoT Sensor Stream", "(Automated Telemetry)", bg="#fef2f2", edge="#dc2626", boxstyle="square,pad=0.2")
    # 3. Yard Physical Assets (Right)
    draw_box(ax, 8.4, 2.3, 2.2, 1.8, "Yard Cranes &\nBay Transporters", "(Field Execution Units)", bg="#f1f5f9", edge="#475569", boxstyle="square,pad=0.2")
    # 4. Monitoring & ERP System (Bottom)
    draw_box(ax, 4.2, 0.4, 2.6, 1.1, "Shipyard ERP / MES &\nExecutive Dashboard", "(Enterprise Layer)", bg="#f0fdf4", edge="#16a34a", boxstyle="square,pad=0.2")

    # Data Flows (Arrows)
    # Planner <-> Platform
    draw_arrow(ax, 2.6, 3.5, 4.0, 3.5, "Shipyard Instance Config &\nBlock Dimensions")
    draw_arrow(ax, 4.0, 2.9, 2.6, 2.9, "Visual Plan, Gantt Timeline &\nStage 5 Feasibility Audit")

    # Disruption Source -> Platform
    draw_arrow(ax, 5.5, 4.6, 5.5, 4.2, "Disruption Events (Crane Failure,\nRush Block, Temporal Slip)")

    # Platform -> Field Assets
    draw_arrow(ax, 7.0, 3.5, 8.4, 3.5, "Dispatched Work Orders &\nRepaired Movement Coordinates")
    draw_arrow(ax, 8.4, 2.9, 7.0, 2.9, "Operational Status &\nCrane Coordinates")

    # Platform -> ERP
    draw_arrow(ax, 5.5, 2.2, 5.5, 1.5, "Exported Metrics (Tardiness,\nLayout Churn, KPIs)")

    plt.tight_layout()
    plt.savefig('docs/presentation_assets/dfd_level_0.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated dfd_level_0.png")

# ==============================================================================
# 3. DATA FLOW DIAGRAM - LEVEL 1
# ==============================================================================
def create_dfd_level_1():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    ax.text(6.5, 7.6, "Data Flow Diagram - Level 1 (Major System Subsystems)", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")

    # Processes (5 Main Processes)
    p1 = draw_box(ax, 0.8, 5.2, 2.8, 1.4, "1.0 Ingest & Validate\nDisruption Event", "Schema Normalization (ADR-001)", bg="#eff6ff", edge="#2563eb")
    p2 = draw_box(ax, 4.8, 5.2, 3.2, 1.4, "2.0 Calculate Spatial-\nTemporal Blast Radius", "Transitive Constraint Closure", bg="#fffbeb", edge="#d97706")
    p3 = draw_box(ax, 9.2, 5.2, 3.0, 1.4, "3.0 Warm-Start Re-plan\n(Neighborhood ALNS)", "Pruned Search & Churn Penalties", bg="#fef2f2", edge="#dc2626")
    p4 = draw_box(ax, 9.2, 2.0, 3.0, 1.4, "4.0 Validate Stage 5\nFeasibility Oracle", "Kinematics & Non-overlap Check", bg="#f0fdf4", edge="#16a34a")
    p5 = draw_box(ax, 4.8, 2.0, 3.2, 1.4, "5.0 Stream Digital Twin &\nPersist Versioned Plan", "WebSocket Hub & PostgreSQL", bg="#f3e8ff", edge="#9333ea")

    # Data Stores (Horizontal bars)
    def draw_datastore(x, y, w, h, ds_id, name):
        ax.plot([x, x+w], [y, y], color="#475569", lw=2)
        ax.plot([x, x+w], [y+h, y+h], color="#475569", lw=2)
        ax.plot([x, x], [y, y+h], color="#475569", lw=2)
        ax.text(x + 0.35, y + h/2, ds_id, ha='center', va='center', fontsize=8.5, fontweight='bold', color="#0284c7")
        ax.text(x + w*0.55, y + h/2, name, ha='center', va='center', fontsize=8.5, fontweight='semibold', color="#1e293b")

    draw_datastore(0.8, 3.6, 2.8, 0.6, "DS-1", "Current Active Plan Store")
    draw_datastore(4.8, 3.6, 3.2, 0.6, "DS-2", "Shape Cache & Geometry DB")
    draw_datastore(0.8, 1.5, 2.8, 0.6, "DS-3", "Disruption Ledger (Events)")
    draw_datastore(4.8, 0.4, 3.2, 0.6, "DS-4", "Plan Version History")
    draw_datastore(9.2, 0.4, 3.0, 0.6, "DS-5", "Prometheus Telemetry Store")

    # External Entities
    draw_box(ax, 0.8, 7.0, 2.0, 0.7, "Event Stream / IoT", "", bg="#f8fafc", edge="#64748b", boxstyle="square,pad=0.2")
    draw_box(ax, 4.8, 7.0, 2.2, 0.7, "Digital Twin UI", "", bg="#f8fafc", edge="#64748b", boxstyle="square,pad=0.2")

    # Arrows
    draw_arrow(ax, 1.8, 7.0, 1.8, 6.6, "Raw Event")
    draw_arrow(ax, 3.6, 5.9, 4.8, 5.9, "Validated Event")
    draw_arrow(ax, 8.0, 5.9, 9.2, 5.9, "Affected & Frozen Sets")
    draw_arrow(ax, 10.7, 5.2, 10.7, 3.4, "Repaired Schedule")
    draw_arrow(ax, 9.2, 2.7, 8.0, 2.7, "Stage-5 Certified Plan")
    draw_arrow(ax, 5.9, 2.7, 5.9, 7.0, "30 FPS WS Stream")

    # DS interactions
    draw_arrow(ax, 2.2, 3.6, 5.2, 5.2, "Baseline Plan")
    draw_arrow(ax, 6.4, 4.2, 6.4, 5.2, "Block Geometry")
    draw_arrow(ax, 1.8, 5.2, 1.8, 4.2, "Log Event")
    draw_arrow(ax, 5.5, 2.0, 5.5, 1.0, "New Plan Version")
    draw_arrow(ax, 10.7, 2.0, 10.7, 1.0, "Record Latency & Churn")

    plt.tight_layout()
    plt.savefig('docs/presentation_assets/dfd_level_1.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated dfd_level_1.png")

# ==============================================================================
# 4. DATA FLOW DIAGRAM - LEVEL 2 (PROCESS 3.0 WARM-START RE-PLANNING & BLAST RADIUS)
# ==============================================================================
def create_dfd_level_2():
    fig, ax = plt.subplots(figsize=(13, 7.5), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.5)
    ax.axis('off')
    
    ax.text(6.5, 7.1, "Data Flow Diagram - Level 2: Process 3.0 (Warm-Start Reactive ALNS)", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")

    # Sub-processes
    p31 = draw_box(ax, 0.6, 4.8, 2.6, 1.4, "3.1 Seed Identification", "Identify Primary Colliding\nor Disrupted Blocks", bg="#fef3c7", edge="#d97706")
    p32 = draw_box(ax, 3.8, 4.8, 2.8, 1.4, "3.2 Transitive Constraint\nPropagation Engine", "Iterative R-Tree Polygon\nOverlap Checks in Bay", bg="#fffbeb", edge="#d97706")
    p33 = draw_box(ax, 7.2, 4.8, 2.5, 1.4, "3.3 Frozen-Core\nSnapshot Isolation", "Lock Unaffected Blocks at\nStatic (x, y, t) Coordinates", bg="#eff6ff", edge="#2563eb")
    p34 = draw_box(ax, 10.2, 4.8, 2.4, 1.4, "3.4 ALNS Destroy\nOperator", "Remove Seed & Rippled\nBlocks from Schedule", bg="#fef2f2", edge="#dc2626")

    p35 = draw_box(ax, 8.4, 1.8, 2.8, 1.4, "3.5 Warm-Start Repair\nOperator", "Greedy/Regret Insertion with\nPrior Coordinates Affinity", bg="#fef2f2", edge="#dc2626")
    p36 = draw_box(ax, 4.2, 1.8, 3.0, 1.4, "3.6 Multi-Objective Cost &\nChurn Evaluation", "Cost = a*Tardiness + b*Churn\n+ c*Makespan", bg="#f0fdf4", edge="#16a34a")
    p37 = draw_box(ax, 0.8, 1.8, 2.4, 1.4, "3.7 Termination Gate", "Sub-3s Budget or ALNS\nConvergence Check", bg="#f3e8ff", edge="#9333ea")

    # Connectors
    draw_arrow(ax, 3.2, 5.5, 3.8, 5.5, "Primary Seeds")
    draw_arrow(ax, 6.6, 5.5, 7.2, 5.5, "Affected Set (B_aff)")
    draw_arrow(ax, 9.7, 5.5, 10.2, 5.5, "Blast Radius")
    draw_arrow(ax, 11.4, 4.8, 10.2, 3.2, "Unassigned Blocks")
    draw_arrow(ax, 8.4, 2.5, 7.2, 2.5, "Candidate Plan")
    draw_arrow(ax, 4.2, 2.5, 3.2, 2.5, "Score & Metrics")
    
    # Feedback loop for ALNS
    draw_arrow(ax, 9.8, 3.2, 11.0, 4.2, "Next Iteration (if not converged)", rad=-0.3, color="#dc2626")
    draw_arrow(ax, 0.8, 2.5, 0.2, 4.0, "Accepted Repair Solution", color="#16a34a")

    # Inputs/Outputs
    ax.text(0.6, 6.6, "Input: Disruption D & Current Schedule P", fontsize=8.5, fontweight='bold', color="#0369a1")
    ax.text(0.8, 0.8, "Output: Certified Feasible Re-optimized Plan (>=80% Plan Stability, <3.0s Latency)", fontsize=8.5, fontweight='bold', color="#166534")

    plt.tight_layout()
    plt.savefig('docs/presentation_assets/dfd_level_2.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated dfd_level_2.png")

# ==============================================================================
# 5. USE CASE DIAGRAM
# ==============================================================================
def create_use_case_diagram():
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.5)
    ax.axis('off')
    
    ax.text(6.0, 7.1, "Use Case Diagram: ForgeOpt Digital Twin & Optimizer", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")

    # Boundary Box
    system_box = Rectangle((2.8, 0.4), 6.4, 6.4, fill=False, edgecolor="#94a3b8", linewidth=1.5, linestyle="--")
    ax.add_patch(system_box)
    ax.text(3.1, 6.5, "System Boundary: ForgeOpt Platform", fontsize=9.5, fontweight='bold', color="#475569")

    # Actors
    def draw_actor(x, y, name, role):
        # Head
        ax.add_patch(Circle((x, y + 0.45), 0.18, facecolor="#ffffff", edgecolor="#0f172a", lw=1.5))
        # Body
        ax.plot([x, x], [y + 0.27, y - 0.15], color="#0f172a", lw=1.5)
        # Arms
        ax.plot([x - 0.25, x + 0.25], [y + 0.12, y + 0.12], color="#0f172a", lw=1.5)
        # Legs
        ax.plot([x, x - 0.2], [y - 0.15, y - 0.45], color="#0f172a", lw=1.5)
        ax.plot([x, x + 0.2], [y - 0.15, y - 0.45], color="#0f172a", lw=1.5)
        ax.text(x, y - 0.65, name, ha='center', va='center', fontsize=9, fontweight='bold', color="#0f172a")
        ax.text(x, y - 0.85, role, ha='center', va='center', fontsize=7.5, color="#64748b")

    draw_actor(1.2, 4.5, "Yard Operations\nPlanner", "(Primary Actor)")
    draw_actor(1.2, 1.8, "Disruption Simulator\n/ IoT Stream", "(Secondary Actor)")
    draw_actor(10.6, 3.5, "Observability\nAuditor", "(System Actor)")

    # Use Cases (Ovals)
    def draw_use_case(x, y, w, h, text, bg="#e0f2fe", edge="#0284c7"):
        oval = patches.Ellipse((x, y), w, h, facecolor=bg, edgecolor=edge, linewidth=1.5, zorder=3)
        ax.add_patch(oval)
        ax.text(x, y, text, ha='center', va='center', fontsize=8, fontweight='semibold', color="#0f172a", zorder=4)

    draw_use_case(4.5, 5.8, 2.5, 0.75, "Upload Yard & Block\nInstance File")
    draw_use_case(4.5, 4.7, 2.6, 0.75, "Inspect 2D Bay Layout\n& Gantt Scrubber")
    draw_use_case(4.5, 3.6, 2.6, 0.75, "Inject Disruption Event\n(Crane / Rush Block)")
    draw_use_case(7.6, 3.6, 2.5, 0.75, "Calculate Spatial-Temporal\nBlast Radius", bg="#fffbeb", edge="#d97706")
    draw_use_case(7.6, 2.5, 2.5, 0.75, "Execute Warm-Start\nReactive ALNS", bg="#fef2f2", edge="#dc2626")
    draw_use_case(7.6, 1.4, 2.5, 0.75, "Certify Stage 5\nFeasibility Oracle", bg="#f0fdf4", edge="#16a34a")
    draw_use_case(4.5, 1.1, 2.6, 0.75, "Monitor Latency, Churn\n& Tardiness Dashboard", bg="#f3e8ff", edge="#9333ea")

    # Lines Actor -> Use Cases
    ax.plot([1.5, 3.3], [4.6, 5.8], color="#334155", lw=1.2)
    ax.plot([1.5, 3.2], [4.5, 4.7], color="#334155", lw=1.2)
    ax.plot([1.5, 3.2], [4.3, 3.6], color="#334155", lw=1.2)
    
    ax.plot([1.5, 3.2], [1.8, 3.6], color="#334155", lw=1.2)
    ax.plot([1.5, 3.2], [1.7, 1.1], color="#334155", lw=1.2)

    ax.plot([10.3, 8.8], [3.5, 1.4], color="#334155", lw=1.2)
    ax.plot([10.3, 5.8], [3.5, 1.1], color="#334155", lw=1.2)

    # <<include>> and <<extend>> relationships
    draw_arrow(ax, 5.8, 3.6, 6.3, 3.6, "<<include>>", color="#0284c7")
    draw_arrow(ax, 7.6, 3.2, 7.6, 2.9, "<<include>>", color="#0284c7")
    draw_arrow(ax, 7.6, 2.1, 7.6, 1.8, "<<include>>", color="#0284c7")

    plt.tight_layout()
    plt.savefig('docs/presentation_assets/use_case_diagram.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated use_case_diagram.png")

# ==============================================================================
# 6. SEQUENCE DIAGRAM
# ==============================================================================
def create_sequence_diagram():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    ax.text(6.5, 7.6, "Sequence Diagram: Sub-3s Reactive Replanning Under Crane Failure", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")

    lifelines = [
        (1.2, "Yard Planner /\nDigital Twin UI"),
        (3.4, "FastAPI Gateway\n(forgeopt-server)"),
        (5.6, "Blast Radius Engine\n(blast_radius.py)"),
        (7.8, "Warm-Start ALNS\n(warm_start_alns.py)"),
        (10.0, "Geometry Oracle\n(geometry_oracle.py)"),
        (11.8, "Prometheus &\nVersion DB")
    ]

    for lx, name in lifelines:
        draw_box(ax, lx - 0.9, 6.6, 1.8, 0.7, name, "", bg="#f8fafc", edge="#0284c7", boxstyle="square,pad=0.15")
        ax.plot([lx, lx], [6.6, 0.4], color="#94a3b8", linestyle="--", lw=1.2, zorder=1)

    # Sequential Messages (y starts at 6.2 down to 0.8)
    steps = [
        (6.1, 1.2, 3.4, "1: POST /api/v1/disruptions/inject (Crane C1 Outage @ t=500)", "#2563eb", False),
        (5.5, 3.4, 5.6, "2: calculate_blast_radius(event, current_plan)", "#d97706", False),
        (4.9, 5.6, 10.0, "3: query_transitive_spatial_overlaps(B_seeds)", "#d97706", False),
        (4.3, 10.0, 5.6, "4: return affected_blocks, frozen_blocks", "#64748b", True),
        (3.7, 5.6, 7.8, "5: repair_schedule(B_affected, B_frozen, max_t=3.0s)", "#dc2626", False),
        (3.1, 7.8, 10.0, "6: check_stage5_kinematic_slots(candidate_plan)", "#16a34a", False),
        (2.5, 10.0, 7.8, "7: 100% Feasible Certified (zero-defect)", "#16a34a", True),
        (1.9, 7.8, 11.8, "8: persist_plan_version() & push_metrics()", "#9333ea", False),
        (1.3, 7.8, 3.4, "9: return repaired_plan (Churn < 15%, Latency = 1.42s)", "#2563eb", True),
        (0.7, 3.4, 1.2, "10: WebSocket 30 FPS Coordinate Stream Update", "#0284c7", True)
    ]

    for y, x1, x2, msg, col, is_dash in steps:
        style = '--' if is_dash else '-'
        arrow = FancyArrowPatch((x1, y), (x2, y),
                                arrowstyle='-|>',
                                mutation_scale=12,
                                color=col,
                                linewidth=1.5,
                                linestyle=style,
                                zorder=3)
        ax.add_patch(arrow)
        mx = (x1 + x2)/2
        ax.text(mx, y + 0.13, msg, ha='center', va='center', fontsize=7.5, fontweight='semibold', color=col,
                bbox=dict(boxstyle='square,pad=0.1', facecolor='white', edgecolor='none', alpha=0.9), zorder=4)

    plt.tight_layout()
    plt.savefig('docs/presentation_assets/sequence_diagram.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated sequence_diagram.png")

if __name__ == "__main__":
    create_architecture_diagram()
    create_dfd_level_0()
    create_dfd_level_1()
    create_dfd_level_2()
    create_use_case_diagram()
    create_sequence_diagram()
    print("All diagrams generated successfully in docs/presentation_assets/")
