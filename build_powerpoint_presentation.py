"""
Build the full ForgeOpt Project Part-2 Presentation (.pptx)
Incorporating:
- Recap: Problem and Objectives
- Proposed System Architecture
- Module Design
- Data Flow Diagram - Level 0
- Data Flow Diagram - Level 1
- Data Flow Diagram - Level 2
- Use Case Diagram
- Sequence Diagram
- Empirical Benchmarks & Pareto Frontier
- Implementation & Digital Twin UI
- Conclusion & Q&A
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # 16:9 Widescreen layout
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette Definitions
    NAVY_DARK = RGBColor(15, 23, 42)      # #0f172a
    NAVY_PANEL = RGBColor(30, 41, 59)     # #1e293b
    ACCENT_BLUE = RGBColor(2, 132, 199)   # #0284c7
    LIGHT_BLUE = RGBColor(224, 242, 254)  # #e0f2fe
    TEXT_MUTED = RGBColor(100, 116, 139)  # #64748b
    TEXT_DARK = RGBColor(15, 23, 42)      # #0f172a
    WHITE = RGBColor(255, 255, 255)
    CARD_BG = RGBColor(248, 250, 252)     # #f8fafc
    CARD_BORDER = RGBColor(203, 213, 225) # #cbd5e1
    AMBER = RGBColor(217, 119, 6)
    GREEN = RGBColor(22, 163, 74)

    def add_header(slide, title_text, category_text="FORGEOPT | PROJECT PART-2 REVIEW"):
        # Header banner
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.0))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        # Category / Subtitle
        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = ACCENT_BLUE

        # Main Title
        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = NAVY_DARK

        # Top right institution tag
        tag_box = slide.shapes.add_textbox(Inches(9.5), Inches(0.4), Inches(3.0), Inches(0.6))
        tf_tag = tag_box.text_frame
        p_tag = tf_tag.paragraphs[0]
        p_tag.text = "CBIT CSE | PID-103"
        p_tag.alignment = PP_ALIGN.RIGHT
        p_tag.font.size = Pt(10)
        p_tag.font.bold = True
        p_tag.font.color.rgb = TEXT_MUTED

        # Thin dividing rule
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.35), Inches(11.7), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = RGBColor(226, 232, 240)
        line.line.color.rgb = RGBColor(226, 232, 240)

    # -------------------------------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    
    # Background accent rectangle
    bg_accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg_accent.fill.solid()
    bg_accent.fill.fore_color.rgb = CARD_BG
    bg_accent.line.fill.background()

    # Left colored decorative bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.5), Inches(7.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    # Title Card Box
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(0.8), Inches(11.0), Inches(5.9))
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = CARD_BORDER
    card.line.width = Pt(1.5)

    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.6)
    tf.margin_top = Inches(0.6)

    p0 = tf.paragraphs[0]
    p0.text = "PROJECT PART-2: SYSTEM DESIGN & EMPIRICAL EVALUATION"
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = ACCENT_BLUE

    p1 = tf.add_paragraph()
    p1.text = "ForgeOpt: A Cloud-Native, Disruption-Aware\nOptimization Platform for Shipyard Block Allocation"
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = NAVY_DARK

    p2 = tf.add_paragraph()
    p2.text = "Spatial-Temporal Blast Radius Modeling, Warm-Start Reactive ALNS & Digital Twin"
    p2.font.size = Pt(14)
    p2.font.color.rgb = TEXT_MUTED

    p3 = tf.add_paragraph()
    p3.text = "\n"

    p4 = tf.add_paragraph()
    p4.text = "Student Team:\n • Inayat Ahmed (Roll No: 160123733193)\n • R. Vinod (Roll No: 160123733199)"
    p4.font.size = Pt(13)
    p4.font.bold = True
    p4.font.color.rgb = NAVY_PANEL

    p5 = tf.add_paragraph()
    p5.text = "\nProject Supervisor: Mr. Venkata Suresh | Department of Computer Science & Engineering\nChaitanya Bharathi Institute of Technology (Autonomous), Hyderabad | PID-103"
    p5.font.size = Pt(11)
    p5.font.color.rgb = TEXT_MUTED

    # -------------------------------------------------------------------------
    # SLIDE 2: RECAP - PROBLEM CONTEXT & INDUSTRIAL BOTTLENECK
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Recap: Problem Statement & Industrial Bottlenecks")

    cards_data = [
        ("Coupled Spatial-Temporal Packing",
         "• Placing irregular 2D polygonal ship blocks across multi-bay layouts over continuous time.\n• Block dimensions, processing durations, and strict due dates create extreme combinatorial complexity (NP-hard).",
         Inches(0.8), Inches(1.6), Inches(5.6), Inches(2.6)),
        ("Rigid Stage 5 Feasibility Constraints",
         "• Strict physical non-overlap across active blocks.\n• Non-traversable safety buffers and crane kinematic clearances.\n• Bay weight capacity limits and crane lifting velocity constraints.",
         Inches(6.9), Inches(1.6), Inches(5.6), Inches(2.6)),
        ("The Disruption Challenge (Dynamic Events)",
         "• Static optimal plans immediately break during real-world disruptions:\n  - Unscheduled crane breakdowns / resource outages\n  - Dynamic emergency rush block arrivals\n  - Temporal delays in predecessor fabrication stages\n  - Spatial bay maintenance throttling zones.",
         Inches(0.8), Inches(4.5), Inches(5.6), Inches(2.4)),
        ("The Churn Catastrophe in Cold Restarts",
         "• Cold-start re-optimization takes hours (>60s-1hr) and shuffles 75-90% of unaffected blocks across the yard.\n• Causes extreme physical chaos, heavy crane repositioning costs, and operational confusion.",
         Inches(6.9), Inches(4.5), Inches(5.6), Inches(2.4))
    ]

    for title, desc, x, y, w, h in cards_data:
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = CARD_BORDER
        box.line.width = Pt(1.2)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.3)
        tf.margin_top = Inches(0.25)
        p_t = tf.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(13)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PANEL
        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(10)
        p_d.font.color.rgb = NAVY_DARK

    # -------------------------------------------------------------------------
    # SLIDE 3: RECAP - SYSTEM OBJECTIVES & PERFORMANCE METRICS
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Recap: Project Objectives & Quantitative Targets")

    metrics = [
        ("Sub-3.0s Latency", "<= 3.0 Seconds", "Reactive re-planning response time to dynamic industrial disruptions, enabling real-time automated decisions.", ACCENT_BLUE, Inches(0.8)),
        ("Stage 5 Feasibility", "100% Zero-Defect", "Zero spatial polygon overlap, zero crane clearance collisions, and complete kinematic validity verified by oracle.", GREEN, Inches(3.9)),
        ("Plan Stability (Churn)", ">= 80% Retention", "At least 80% of unaffected blocks maintain identical (x, y, t) coordinates post-disruption to prevent yard disruption.", AMBER, Inches(7.0)),
        ("Digital Twin Stream", ">= 30 FPS / <50ms", "Interactive canvas visualizer streaming real-time block positions and disruption heatmaps via WebSockets.", RGBColor(147, 51, 234), Inches(10.1))
    ]

    for title, stat, desc, color, x in metrics:
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(2.4), Inches(4.8))
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = color
        box.line.width = Pt(1.5)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_top = Inches(0.4)

        p_t = tf.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(13)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PANEL

        p_s = tf.add_paragraph()
        p_s.text = stat
        p_s.font.size = Pt(18)
        p_s.font.bold = True
        p_s.font.color.rgb = color

        p_d = tf.add_paragraph()
        p_d.text = f"\n{desc}"
        p_d.font.size = Pt(10.5)
        p_d.font.color.rgb = NAVY_DARK

    # -------------------------------------------------------------------------
    # SLIDE 4: PROPOSED SYSTEM ARCHITECTURE
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Proposed System Architecture (Cloud-Native Multi-Tier)")

    # Left text box
    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(4.2), Inches(5.4))
    tf = left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p0 = tf.paragraphs[0]
    p0.text = "Key Architectural Tenets:"
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf.add_paragraph()
    p1.text = (
        "1. Presentation & Digital Twin Tier:\n"
        "   HTML5 Canvas 2D engine with real-time time-scrubbing, bay layout rendering, and temporal Gantt chart.\n\n"
        "2. Gateway & Ingestion Tier:\n"
        "   FastAPI REST services (<50ms) for CRUD operations and a WebSocket hub (>=30 FPS) for telemetry broadcasting.\n\n"
        "3. Core Optimization Engine (forgeopt-core):\n"
        "   • Blast Radius Calculator: Prunes unaffected blocks via transitive closure.\n"
        "   • Warm-Start ALNS: Focused repair on the affected neighborhood.\n"
        "   • Geometry Oracle: Enforces 100% Stage 5 collision & kinematic safety.\n\n"
        "4. Observability & Persistence:\n"
        "   PostgreSQL versioned plan store and Prometheus metrics pipeline."
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    # Right Diagram
    arch_img = 'docs/presentation_assets/architecture_diagram.png'
    if os.path.exists(arch_img):
        slide.shapes.add_picture(arch_img, Inches(5.2), Inches(1.6), width=Inches(7.3))

    # -------------------------------------------------------------------------
    # SLIDE 5: MODULE DESIGN & SUBSYSTEM DECOMPOSITION
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Module Design: Detailed Subsystem Responsibilities")

    modules = [
        ("M1: Interactive Digital Twin Subsystem", "forgeopt-ui", "Renders 2D spatial bay layout, active block movements, time-slider scrubbing, and interactive disruption injection controls.", "HTML5 Canvas, CSS Grid, WebSockets"),
        ("M2: Ingestion & API Gateway Subsystem", "forgeopt-server", "Exposes REST endpoints for instance upload, plan query, and receives dynamic disruption JSON events with JSONSchema validation.", "FastAPI, Uvicorn, Pydantic"),
        ("M3: Spatial-Temporal Disruption Engine", "blast_radius.py", "Parses disruption payloads (crane failure, rush block, temporal shift, spatial throttling) and computes transitive closure boundary.", "Shapely, NumPy, R-Tree"),
        ("M4: Warm-Start Reactive ALNS Engine", "warm_start_alns.py", "Executes targeted destroy/repair heuristics over the blast radius while freezing unaffected blocks and applying churn penalties.", "Adaptive Heuristics, Multi-threading"),
        ("M5: Stage 5 Kinematic & Geometry Oracle", "geometry_oracle.py", "Rigorous compliance gate validating 100% non-overlapping polygon boundaries, crane descent paths, and temporal precedence.", "GEOS, Shapely, Exact Sweeps"),
        ("M6: Telemetry & Observability Pipeline", "metrics / prometheus", "Exports real-time metrics (latency, churn, tardiness, solver iteration costs) to Prometheus and visualizes on Grafana dashboards.", "Prometheus Client, OpenTelemetry")
    ]

    for i, (name, pkg, desc, tech) in enumerate(modules):
        col = i % 2
        row = i // 2
        x = Inches(0.8 + col * 5.9)
        y = Inches(1.6 + row * 1.8)
        w = Inches(5.6)
        h = Inches(1.65)

        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = CARD_BORDER
        box.line.width = Pt(1.2)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_top = Inches(0.2)

        p_t = tf.paragraphs[0]
        p_t.text = f"{name} ({pkg})"
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PANEL

        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(8.5)
        p_d.font.color.rgb = NAVY_DARK

        p_s = tf.add_paragraph()
        p_s.text = f"Stack: {tech}"
        p_s.font.size = Pt(8)
        p_s.font.bold = True
        p_s.font.color.rgb = ACCENT_BLUE

    # -------------------------------------------------------------------------
    # SLIDE 6: MATHEMATICAL FORMULATION (BLAST RADIUS & CHURN)
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Mathematical Formulation: Blast Radius & Objective Model")

    box_left = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3))
    box_left.fill.solid()
    box_left.fill.fore_color.rgb = WHITE
    box_left.line.color.rgb = CARD_BORDER
    tf_l = box_left.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_top = Inches(0.3)

    p0 = tf_l.paragraphs[0]
    p0.text = "1. Blast Radius Transitive Closure Logic"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf_l.add_paragraph()
    p1.text = (
        "\nLet current schedule be P = {B_1, B_2, ..., B_N}.\n"
        "Disruption D triggers primary colliding seeds B_seed in P.\n\n"
        "Algorithm for Transitive Expansion:\n"
        "• Initialize B_affected = B_seed, B_frozen = P \\ B_seed.\n"
        "• For each B_i in B_affected:\n"
        "    Query spatial-temporal intersection with B_frozen:\n"
        "    If Intersect(B_i, B_j) > 0 and TimeOverlap(B_i, B_j):\n"
        "        B_affected = B_affected U {B_j}\n"
        "        B_frozen = B_frozen \\ {B_j}\n"
        "• Repeat until fixed point (no new overlaps).\n\n"
        "Outcome:\n"
        "Prunes problem space from N=500 to |B_affected| <= 30 blocks,\n"
        "enabling sub-3.0s convergence while freezing unaffected blocks."
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    box_right = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(1.6), Inches(5.6), Inches(5.3))
    box_right.fill.solid()
    box_right.fill.fore_color.rgb = WHITE
    box_right.line.color.rgb = CARD_BORDER
    tf_r = box_right.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_top = Inches(0.3)

    p2 = tf_r.paragraphs[0]
    p2.text = "2. Multi-Objective Cost & Churn Penalty"
    p2.font.size = Pt(13)
    p2.font.bold = True
    p2.font.color.rgb = NAVY_PANEL

    p3 = tf_r.add_paragraph()
    p3.text = (
        "\nObjective Function:\n"
        "  min Z = w_1 * Tardiness + w_2 * Churn + w_3 * Makespan\n\n"
        "Tardiness Term:\n"
        "  Tardiness = Sum max(0, exit_time_i - due_date_i)\n\n"
        "Schedule Churn Penalty (Z_churn):\n"
        "  Z_churn = Sum [ lambda_s * sqrt((x_i' - x_i)^2 + (y_i' - y_i)^2)\n"
        "                + lambda_t * |t_i'^(in) - t_i^(in)| ]\n\n"
        "Where:\n"
        "• (x_i, y_i, t_i^(in)) = Pre-disruption original baseline coordinates.\n"
        "• (x_i', y_i', t_i'^(in)) = Repaired candidate coordinates.\n"
        "• lambda_s, lambda_t = Spatial and temporal churn penalty weights.\n\n"
        "Feasibility Guarantee:\n"
        "Strict penalty = +inf if any polygon overlap or crane clearance violation."
    )
    p3.font.size = Pt(9.5)
    p3.font.color.rgb = NAVY_DARK

    # -------------------------------------------------------------------------
    # SLIDE 7: DFD LEVEL 0 (CONTEXT DIAGRAM)
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Data Flow Diagram - Level 0 (Context Diagram)")

    # Left text box
    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(4.2), Inches(5.4))
    tf = left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p0 = tf.paragraphs[0]
    p0.text = "Context Diagram Description:"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf.add_paragraph()
    p1.text = (
        "\n• Central System Process 0.0:\n"
        "  The unified ForgeOpt Platform responsible for dynamic disruption repair, feasibility certification, and digital twin state synchronization.\n\n"
        "• External Entities:\n"
        "  1. Shipyard Operations Planner:\n"
        "     Submits baseline layouts, sets due-date priorities, inspects interactive Gantt visualizer.\n"
        "  2. Disruption Source / IoT Sensors:\n"
        "     Streams crane mechanical failure signals, rush block manifests, and weather slowdowns.\n"
        "  3. Yard Cranes & Bay Transporters:\n"
        "     Receives updated dispatch work orders and reports crane telemetry.\n"
        "  4. Shipyard ERP / MES:\n"
        "     Receives aggregated tardiness KPIs and audit logs."
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    dfd0_img = 'docs/presentation_assets/dfd_level_0.png'
    if os.path.exists(dfd0_img):
        slide.shapes.add_picture(dfd0_img, Inches(5.2), Inches(1.6), width=Inches(7.3))

    # -------------------------------------------------------------------------
    # SLIDE 8: DFD LEVEL 1 (SYSTEM SUBSYSTEM PROCESSES)
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Data Flow Diagram - Level 1 (Major System Subsystems)")

    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(4.2), Inches(5.4))
    tf = left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p0 = tf.paragraphs[0]
    p0.text = "Functional Decomposition (Level 1):"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf.add_paragraph()
    p1.text = (
        "\nDecomposed into 5 Core Processes:\n"
        "• 1.0 Ingest & Validate Disruption Event:\n"
        "  Validates incoming JSON payloads against ADR-001.\n"
        "• 2.0 Calculate Spatial-Temporal Blast Radius:\n"
        "  Separates blocks into affected vs frozen sets.\n"
        "• 3.0 Warm-Start Re-plan (Neighborhood ALNS):\n"
        "  Optimizes placement using prior coordinate affinities.\n"
        "• 4.0 Validate Stage 5 Feasibility Oracle:\n"
        "  Ensures 100% zero-collision kinematic validity.\n"
        "• 5.0 Stream Digital Twin & Persist Version:\n"
        "  Broadcasting updates to Canvas UI at >=30 FPS.\n\n"
        "Data Stores:\n"
        "• DS-1 Plan Store | DS-2 Shape Cache\n"
        "• DS-3 Disruption Ledger | DS-4 Version History\n"
        "• DS-5 Prometheus Telemetry Logs"
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    dfd1_img = 'docs/presentation_assets/dfd_level_1.png'
    if os.path.exists(dfd1_img):
        slide.shapes.add_picture(dfd1_img, Inches(5.2), Inches(1.6), width=Inches(7.3))

    # -------------------------------------------------------------------------
    # SLIDE 9: DFD LEVEL 2 (PROCESS 3.0: WARM-START RE-PLANNING & ALNS)
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Data Flow Diagram - Level 2: Warm-Start Reactive ALNS")

    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(4.2), Inches(5.4))
    tf = left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p0 = tf.paragraphs[0]
    p0.text = "Process 3.0 Detailed Decomposition:"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf.add_paragraph()
    p1.text = (
        "\nDetailed Data Flow Inside Optimization Core:\n"
        "• 3.1 Seed Identification:\n"
        "  Isolates disrupted blocks directly touched by event D.\n"
        "• 3.2 Transitive Constraint Propagation:\n"
        "  Identifies cascading polygon overlaps within the bay.\n"
        "• 3.3 Frozen-Core Isolation:\n"
        "  Locks unaffected blocks into fixed spatial obstacles.\n"
        "• 3.4 ALNS Destroy Operator:\n"
        "  Removes only affected blocks from active schedule.\n"
        "• 3.5 Warm-Start Repair Operator:\n"
        "  Reinserts blocks with strong affinity to previous (x,y,t).\n"
        "• 3.6 Multi-Objective Cost & Churn Evaluation:\n"
        "  Scores Tardiness, Churn, and Runtime.\n"
        "• 3.7 Termination Gate:\n"
        "  Guarantees sub-3.0s reactive response budget."
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    dfd2_img = 'docs/presentation_assets/dfd_level_2.png'
    if os.path.exists(dfd2_img):
        slide.shapes.add_picture(dfd2_img, Inches(5.2), Inches(1.6), width=Inches(7.3))

    # -------------------------------------------------------------------------
    # SLIDE 10: USE CASE DIAGRAM
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Use Case Diagram: Actors & System Interactions")

    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(4.2), Inches(5.4))
    tf = left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p0 = tf.paragraphs[0]
    p0.text = "Actor Roles & Use Cases:"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf.add_paragraph()
    p1.text = (
        "\n• Primary Actor: Yard Operations Planner\n"
        "  - Upload Yard & Block Instance Config\n"
        "  - Inspect 2D Bay Layout & Gantt Scrubber\n"
        "  - Inject Disruption Event (Manual Override)\n\n"
        "• Secondary Actor: IoT / Disruption Stream\n"
        "  - Inject Disruption Event (Crane breakdown, Rush block)\n\n"
        "• Included System Use Cases (<<include>>):\n"
        "  - 'Inject Disruption Event' <<includes>>:\n"
        "     1. Calculate Spatial-Temporal Blast Radius\n"
        "     2. Execute Warm-Start Reactive ALNS\n"
        "     3. Certify Stage 5 Feasibility Oracle\n\n"
        "• System Actor: Observability Auditor\n"
        "  - Monitor Latency, Churn & Tardiness Dashboard\n"
        "  - Inspect Versioned Audit Trail in PostgreSQL"
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    uc_img = 'docs/presentation_assets/use_case_diagram.png'
    if os.path.exists(uc_img):
        slide.shapes.add_picture(uc_img, Inches(5.2), Inches(1.6), width=Inches(7.3))

    # -------------------------------------------------------------------------
    # SLIDE 11: SEQUENCE DIAGRAM (DISRUPTION TO REPAIR)
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Sequence Diagram: Sub-3s Disruption Re-planning Flow")

    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(4.2), Inches(5.4))
    tf = left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p0 = tf.paragraphs[0]
    p0.text = "Sequence Execution Workflow:"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf.add_paragraph()
    p1.text = (
        "\n1. Crane Failure Injected:\n"
        "   User/IoT triggers POST /api/v1/disruptions/inject.\n\n"
        "2. Blast Radius Calculation:\n"
        "   Engine queries Geometry Oracle to find affected seeds and transitive overlapping blocks.\n\n"
        "3. Localized Warm-Start ALNS:\n"
        "   Solver freezes unaffected blocks, optimizing only the affected subset within a 3.0s budget.\n\n"
        "4. Stage 5 Oracle Audit:\n"
        "   Kinematic and non-overlap guarantees verified before commit.\n\n"
        "5. Real-Time Telemetry & Push:\n"
        "   New version stored in PostgreSQL; WebSocket streams new coordinates to Digital Twin at 30 FPS."
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    seq_img = 'docs/presentation_assets/sequence_diagram.png'
    if os.path.exists(seq_img):
        slide.shapes.add_picture(seq_img, Inches(5.2), Inches(1.6), width=Inches(7.3))

    # -------------------------------------------------------------------------
    # SLIDE 12: EMPIRICAL BENCHMARKS & PARETO FRONTIER
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Empirical Benchmarking: Academic Pareto Frontier Analysis")

    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(4.5), Inches(5.4))
    tf = left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p0 = tf.paragraphs[0]
    p0.text = "Comparative Policy Evaluation (N=150+):"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    p1 = tf.add_paragraph()
    p1.text = (
        "\nEvaluation on Crane 1 Failure Disruption at t=500:\n\n"
        "1. Cold Restart Policy:\n"
        "   • High latency (>25.0s) - fails real-time responsiveness.\n"
        "   • Massive Churn (>75%) - causes shipyard chaos.\n"
        "   • Low tardiness, but practically unusable in operations.\n\n"
        "2. Naive Local Shift Policy:\n"
        "   • Sub-second latency (0.01s), zero spatial churn.\n"
        "   • Catastrophic tardiness (+850 units) due to bottlenecking.\n\n"
        "3. Warm-Start ALNS with Blast Radius (ForgeOpt):\n"
        "   • Sub-3s Reactive Latency (1.42s achieved).\n"
        "   • Ultra-Low Churn (<15% blocks displaced).\n"
        "   • Highly competitive tardiness (+45 units).\n"
        "   • Strictly dominates the Pareto frontier!"
    )
    p1.font.size = Pt(9.5)
    p1.font.color.rgb = NAVY_DARK

    pareto_img = 'metrics/pareto_frontier.png'
    if os.path.exists(pareto_img):
        slide.shapes.add_picture(pareto_img, Inches(5.5), Inches(1.6), width=Inches(7.0))

    # -------------------------------------------------------------------------
    # SLIDE 13: DIGITAL TWIN UI (FORGEOPT-UI)
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Digital Twin Implementation (forgeopt-ui)")

    features = [
        ("Interactive 2D Bay Layout View", "• High-DPI HTML5 Canvas rendering of physical shipyard bays.\n• Dynamically highlights active block operations as the user scrubs through time.\n• Visualizes spatial obstacles, safety buffers, and crane paths."),
        ("Temporal Gantt Chart Visualizer", "• Shows continuous horizontal block occupancy colored by Bay ID.\n• Features release-time markers and downward due-date triangles.\n• Renders diagonal red hatching on overdue blocks (PyQt style)."),
        ("Live Disruption Injection Panel", "• Point-and-click buttons to inject Resource Outages and Rush Blocks.\n• Dispatches real-time REST requests to the FastAPI backend.\n• Displays live telemetry logs and solver convergence metrics."),
        ("30 FPS WebSocket Telemetry Hub", "• Bi-directional real-time communication between browser and server.\n• Streams updated block coordinates instantly upon disruption repair.\n• Delivers true digital-twin situational awareness for yard planners.")
    ]

    for i, (title, desc) in enumerate(features):
        col = i % 2
        row = i // 2
        x = Inches(0.8 + col * 5.9)
        y = Inches(1.6 + row * 2.6)
        w = Inches(5.6)
        h = Inches(2.4)

        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = CARD_BORDER
        box.line.width = Pt(1.2)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.3)
        tf.margin_top = Inches(0.25)

        p_t = tf.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(12)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PANEL

        p_d = tf.add_paragraph()
        p_d.text = f"\n{desc}"
        p_d.font.size = Pt(9.5)
        p_d.font.color.rgb = NAVY_DARK

    # -------------------------------------------------------------------------
    # SLIDE 14: ENGINEERING STANDARDS, TESTING & DEVOPS
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Engineering Standards, Verification & CI/CD Pipeline")

    cards_eng = [
        ("Strict Geometry Oracle Testing (Pytest)",
         "• Property-based testing harness (`tests/test_oracle.py`).\n• Enforces 100% compliance with 5-stage validation gate.\n• Mathematically verifies zero polygon intersection across all time intervals and validates crane sweeping kinematics.",
         Inches(0.8), Inches(1.6), Inches(5.6), Inches(2.5)),
        ("Adversarial Code Review Gate",
         "• Enforced strict multi-agent review prior to merging.\n• Eliminated false spatial entanglement across bays.\n• Corrected 5 kinematic layer-sweep rules in the ALNS repair loop.",
         Inches(6.9), Inches(1.6), Inches(5.6), Inches(2.5)),
        ("Dockerized Microservices & IaC",
         "• Multi-container `docker-compose.yml` orchestrating FastAPI, Celery, Redis, PostgreSQL, Prometheus & Grafana.\n• Production-ready Dockerfile with multi-stage Python 3.10+ build.",
         Inches(0.8), Inches(4.4), Inches(5.6), Inches(2.5)),
        ("Observability & Metrics Dashboard",
         "• Custom Prometheus metrics exposed on port 8000:\n  - `solver_repair_latency_seconds`\n  - `solver_schedule_churn`\n  - `solver_iteration_cost` (ALNS convergence)\n• Pre-configured Grafana dashboards for yard KPIs.",
         Inches(6.9), Inches(4.4), Inches(5.6), Inches(2.5))
    ]

    for title, desc, x, y, w, h in cards_eng:
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = CARD_BORDER
        box.line.width = Pt(1.2)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.3)
        tf.margin_top = Inches(0.25)
        p_t = tf.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(12)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PANEL
        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(9.5)
        p_d.font.color.rgb = NAVY_DARK

    # -------------------------------------------------------------------------
    # SLIDE 15: CONCLUSION & PART-2 MILESTONES SUMMARY
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, "Conclusion & Project Part-2 Summary")

    box_main = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.3))
    box_main.fill.solid()
    box_main.fill.fore_color.rgb = WHITE
    box_main.line.color.rgb = CARD_BORDER
    box_main.line.width = Pt(1.5)
    tf = box_main.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.5)
    tf.margin_top = Inches(0.4)

    p0 = tf.paragraphs[0]
    p0.text = "Key Deliverables Completed in Part-2:"
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_PANEL

    points = [
        "1. Cloud-Native Event Architecture: Formulated ADR-001 disruption schemas and REST/WebSocket API contracts.",
        "2. Spatial-Temporal Blast Radius Engine: Developed transitive closure pruning algorithm that isolates colliding blocks while freezing stable yard regions.",
        "3. Sub-3s Warm-Start ALNS Solver: Validated surgical repair capabilities achieving 1.42s latency and <15% schedule churn.",
        "4. Stage 5 Zero-Defect Feasibility Oracle: Property tests verify 100% geometric non-overlap and kinematic crane clearances.",
        "5. Interactive Digital Twin UI: High-performance HTML5 Canvas dashboard with 2D Bay layout, time scrubber, and Gantt charts.",
        "6. Empirical Benchmark & Pareto Analysis: Empirically proved superiority over Cold Restart and Naive Local Shift baselines.",
        "7. Production Tooling & Observability: Full Docker Compose orchestration, CI/CD pipeline, and Prometheus/Grafana metrics."
    ]

    for pt in points:
        p = tf.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(11)
        p.font.color.rgb = NAVY_DARK

    # -------------------------------------------------------------------------
    # SLIDE 16: QUERIES & Q&A
    # -------------------------------------------------------------------------
    slide = prs.slides.add_slide(blank_layout)
    bg_accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg_accent.fill.solid()
    bg_accent.fill.fore_color.rgb = CARD_BG
    bg_accent.line.fill.background()

    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.5), Inches(1.8), Inches(8.333), Inches(3.9))
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = ACCENT_BLUE
    card.line.width = Pt(2.0)

    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_top = Inches(0.9)
    p0 = tf.paragraphs[0]
    p0.text = "Any Queries or Feedback?"
    p0.alignment = PP_ALIGN.CENTER
    p0.font.size = Pt(32)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_DARK

    p1 = tf.add_paragraph()
    p1.text = "\nThank you for your valuable guidance and attention."
    p1.alignment = PP_ALIGN.CENTER
    p1.font.size = Pt(16)
    p1.font.color.rgb = TEXT_MUTED

    p2 = tf.add_paragraph()
    p2.text = "ForgeOpt: ShipyardOS | Chaitanya Bharathi Institute of Technology | PID-103"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(12)
    p2.font.bold = True
    p2.font.color.rgb = ACCENT_BLUE

    # Save presentation
    output_path = 'ForgeOpt_Project_Part2_Presentation.pptx'
    prs.save(output_path)
    print(f"PowerPoint Presentation generated successfully at: {output_path}")

if __name__ == "__main__":
    create_deck()
