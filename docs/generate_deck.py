"""Generate diagrams and populate the Build 2036 submission deck for NEXUS."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT = Path(r"c:\Users\dhruv\Desktop\hackathons\build2036")
TEMPLATE = ROOT / "Build 2036 _ Prototype Submission Deck Template.pptx"
OUT_DECK = ROOT / "NEXUS_Build2036_Submission_Deck.pptx"
ASSETS_DIR = ROOT / "nexus" / "docs" / "deck_assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def _font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeui.ttf" if not bold else r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arial.ttf" if not bold else r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _box(draw, xy, fill, outline, title, subtitle="", title_color=(240, 244, 248)):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=14, fill=fill, outline=outline, width=3)
    f_title = _font(22, bold=True)
    f_sub = _font(16, bold=False)
    draw.text((x1 + 18, y1 + 14), title, font=f_title, fill=title_color)
    if subtitle:
        draw.text((x1 + 18, y1 + 48), subtitle, font=f_sub, fill=(180, 195, 215))


def _arrow(draw, x1, y1, x2, y2, color=(59, 130, 246)):
    draw.line((x1, y1, x2, y2), fill=color, width=4)
    # arrowhead
    if abs(x2 - x1) >= abs(y2 - y1):
        d = 10 if x2 > x1 else -10
        draw.polygon([(x2, y2), (x2 - d, y2 - 7), (x2 - d, y2 + 7)], fill=color)
    else:
        d = 10 if y2 > y1 else -10
        draw.polygon([(x2, y2), (x2 - 7, y2 - d), (x2 + 7, y2 - d)], fill=color)


def make_process_flow() -> Path:
    img = Image.new("RGB", (1400, 620), (15, 23, 42))
    d = ImageDraw.Draw(img)
    _box(d, (40, 240, 290, 360), (30, 41, 59), (56, 189, 248), "1. Civic Event", "Flood / Grid / Transit")
    _arrow(d, 290, 300, 350, 300)
    _box(d, (350, 230, 620, 370), (30, 27, 75), (167, 139, 250), "2. Orchestrator", "Routes & tracks trace")
    # Fan-out to 4 specialists
    specs = [
        (690, 40, 990, 145, (63, 15, 25), (248, 113, 113), "Risk Assessor", "Score, cascading risks"),
        (690, 180, 990, 285, (12, 42, 63), (56, 189, 248), "Resource Planner", "Units, cost, bottlenecks"),
        (690, 320, 990, 425, (45, 38, 12), (251, 191, 36), "Policy Advisor", "SOPs, mandatory alerts"),
        (690, 460, 990, 565, (10, 45, 30), (52, 211, 153), "Communications", "Public SMS & media brief"),
    ]
    for x1, y1, x2, y2, fl, ol, t, s in specs:
        cy = (y1 + y2) // 2
        _arrow(d, 620, 300, x1, cy, ol)
        _box(d, (x1, y1, x2, y2), fl, ol, t, s)
        _arrow(d, x2, cy, 1060, 300, ol)
    _box(d, (1060, 175, 1360, 285), (20, 40, 75), (59, 130, 246), "3. Synthesis", "Confidence + Actions")
    _arrow(d, 1210, 285, 1210, 335, (16, 185, 129))
    _box(d, (1060, 335, 1360, 455), (6, 55, 36), (16, 185, 129), "4. HITL Gate", "Approve/Reject + Audit")
    out = ASSETS_DIR / "process_flow.png"
    img.save(out)
    return out


def make_architecture() -> Path:
    img = Image.new("RGB", (1400, 620), (15, 23, 42))
    d = ImageDraw.Draw(img)
    _box(d, (50, 60, 390, 540), (22, 33, 55), (56, 189, 248), "Frontend (Zero-Build)", "HTML5 / CSS3 / Vanilla JS\n- Event Queue & Modal\n- Live Pipeline Chips\n- Expandable Trace\n- HITL Decision Gate\n- In-Browser Fallback")
    _arrow(d, 390, 300, 460, 300)
    _box(d, (460, 60, 880, 540), (26, 36, 62), (99, 102, 241), "Backend (FastAPI + Uvicorn)", "REST Endpoints:\n- POST /api/analyze\n- POST /api/decide\n- GET /api/sessions\n- GET /api/demo-events\n\nOrchestratorAgent\n(asyncio.gather fan-out)")
    _arrow(d, 880, 210, 950, 210)
    _arrow(d, 880, 410, 950, 410)
    _box(d, (950, 80, 1350, 310), (30, 27, 75), (167, 139, 250), "Google Gemini 2.0 Flash", "Structured JSON Mode\n(response_mime_type)\n4 Specialist Prompts\n+ Synthesis Prompt")
    _box(d, (950, 350, 1350, 520), (10, 45, 35), (16, 185, 129), "Session & Audit Store", "Reasoning Trace + Latency\nHuman Decision + Rationale\nTimestamped Audit Log")
    out = ASSETS_DIR / "architecture.png"
    img.save(out)
    return out


def make_ui_snapshot() -> Path:
    img = Image.new("RGB", (1400, 620), (10, 14, 26))
    d = ImageDraw.Draw(img)
    # Header
    d.rectangle((0, 0, 1400, 60), fill=(17, 24, 39), outline=(31, 45, 68))
    d.text((24, 16), "NEXUS  |  Autonomous Civic Intelligence · build2036", font=_font(22, True), fill=(96, 165, 250))
    # Left sidebar
    d.rectangle((16, 76, 330, 600), fill=(17, 24, 39), outline=(31, 45, 68))
    d.text((30, 90), "ACTIVE CIVIC EVENTS", font=_font(16, True), fill=(148, 163, 184))
    _box(d, (28, 130, 318, 235), (26, 42, 74), (59, 130, 246), "CRITICAL: Flash Flood", "Sector 7, Zone B")
    _box(d, (28, 250, 318, 355), (26, 34, 53), (31, 45, 68), "HIGH: Grid Instability", "Hospital District")
    _box(d, (28, 370, 318, 475), (26, 34, 53), (31, 45, 68), "MEDIUM: Transit Gridlock", "Metro Line 2")
    # Center
    _box(d, (350, 80, 1020, 250), (26, 34, 53), (31, 45, 68), "Agent Reasoning Trace (Expandable JSON)", "Orchestrator -> Risk, Resource, Policy, Comms (latency_ms)")
    _box(d, (350, 270, 1020, 445), (20, 38, 70), (59, 130, 246), "NEXUS Recommendation [HIGH CONFIDENCE]", "Primary Action: Deploy mobile pumps & issue SMS evacuation")
    _box(d, (350, 465, 1020, 595), (26, 34, 53), (16, 185, 129), "Human-in-the-Loop Decision Gate", "[Approve]   [Reject]   [Escalate]  + Audit Rationale")
    # Right panel
    d.rectangle((1040, 76, 1384, 600), fill=(17, 24, 39), outline=(31, 45, 68))
    d.text((1056, 90), "SPECIALIST AGENTS", font=_font(16, True), fill=(148, 163, 184))
    _box(d, (1054, 130, 1370, 230), (26, 34, 53), (248, 113, 113), "Risk Assessor", "Score: 88/100 | Pop: 12,000")
    _box(d, (1054, 245, 1370, 345), (26, 34, 53), (56, 189, 248), "Resource Planner", "Est. Cost: $45,000")
    _box(d, (1054, 360, 1370, 460), (26, 34, 53), (251, 191, 36), "Policy Advisor", "SOP-FL-04 | NDMA Alert")
    _box(d, (1054, 475, 1370, 575), (26, 34, 53), (52, 211, 153), "Communications", "SMS + PA Immediate")
    out = ASSETS_DIR / "ui_snapshot.png"
    img.save(out)
    return out


def set_body_text(shape, heading: str, bullets: list[str], font_size: int = 13):
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = heading
    r0.font.name = "Poppins Medium"
    r0.font.size = Pt(16)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(0x20, 0x27, 0x29)

    for b in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(5)
        r = p.add_run()
        r.text = b
        r.font.name = "Poppins"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0x20, 0x27, 0x29)


def build_deck():
    flow_img = make_process_flow()
    arch_img = make_architecture()
    ui_img = make_ui_snapshot()

    prs = pptx.Presentation(str(TEMPLATE))

    # Slide 1: Cover
    s1 = prs.slides[0]
    s1.shapes[1].text_frame.text = "Team Name : NEXUS (build2036)"
    s1.shapes[2].text_frame.text = "Problem Statement : Applied AI & Agentic Intelligence — Autonomous Civic Decision Copilot"
    s1.shapes[3].text_frame.text = "Team Leader Name : Dhruv"
    for idx in (1, 2, 3):
        for r in s1.shapes[idx].text_frame.paragraphs[0].runs:
            r.font.name = "Poppins Medium"
            r.font.size = Pt(14)
            r.font.color.rgb = RGBColor(0x20, 0x27, 0x29)

    # Slide 2: Brief about the Prototype
    s2 = prs.slides[1]
    s2.shapes[1].width = Inches(9.1)
    s2.shapes[1].height = Inches(3.8)
    set_body_text(
        s2.shapes[1],
        "Brief about the Prototype:",
        [
            "NEXUS is a human-in-the-loop (HITL) multi-agent civic intelligence copilot for urban crisis decision-making by 2036.",
            "• Multi-Agent Fan-Out: When a civic incident arrives (flash floods, grid instability, transit failures, or custom events), OrchestratorAgent dispatches 4 specialist LLM agents concurrently via asyncio.gather.",
            "• 4 Specialist Agents: Risk Assessor (cascading risks & score), Resource Planner (units, cost & bottlenecks), Policy Advisor (SOPs & mandatory notifications), and Communications (public SMS & media briefs).",
            "• Explainable & Auditable: Every recommendation includes an expandable JSON reasoning trace, per-agent latency, confidence rating, and a mandatory HITL Approve / Reject / Escalate gate with rationale logging.",
        ],
        font_size=13,
    )

    # Slide 3: Opportunity & USP
    set_body_text(
        prs.slides[2].shapes[1],
        "Opportunity, Differentiation & USP",
        [
            "• Problem Solved: Civic administrators face fragmented sensor/incident feeds and slow manual coordination during emergencies where minutes matter.",
            "• How It Differs: Unlike opaque single-prompt chatbots, NEXUS decomposes decisions across 4 domain-specialized agents running in parallel and enforces structured JSON contracts.",
            "• Unique Selling Proposition (USP):",
            "   1. Glass-Box Reasoning Trace: Every step, input/output, and latency (ms) is inspectable before action.",
            "   2. Mandatory Human-in-the-Loop Gate: AI recommends; humans authorize with logged rationale.",
            "   3. Zero-Build Resilient UI: Runs against FastAPI or falls back to in-browser Gemini API.",
        ],
        font_size=13,
    )

    # Slide 4: Features
    set_body_text(
        prs.slides[3].shapes[1],
        "Key Features Offered by NEXUS",
        [
            "• Parallel Multi-Agent Reasoning: Concurrent execution of Risk, Resource, Policy, and Comms agents.",
            "• Expandable Step-Trace Inspector: Full JSON audit trail with per-agent and total pipeline latency.",
            "• Confidence & Escalation Scoring: Automatic HIGH/MEDIUM/LOW confidence and senior-leadership escalation flags.",
            "• Human-in-the-Loop (HITL) Decision Gate: Approve, Reject, or Escalate with timestamped administrator rationale.",
            "• Pre-Loaded Civic Scenarios + Custom Event Builder: Instant testing for floods, power grids, transit, or custom crises.",
            "• Dual Execution Mode: FastAPI backend orchestration with automatic in-browser Gemini API fallback.",
        ],
        font_size=13,
    )

    # Slide 5: Process Flow Diagram
    s5 = prs.slides[4]
    set_body_text(s5.shapes[1], "Process Flow Diagram", [], font_size=14)
    s5.shapes[1].height = Inches(0.5)
    s5.shapes.add_picture(str(flow_img), Inches(0.5), Inches(1.55), width=Inches(9.0))

    # Slide 6: Wireframes / Mock Diagrams — real UI views
    s6 = prs.slides[5]
    set_body_text(
        s6.shapes[1],
        "UI Layout & Interaction Flow (Dashboard + Custom Event Modal)",
        [],
        font_size=13,
    )
    s6.shapes[1].height = Inches(0.5)
    s6.shapes.add_picture(str(ASSETS_DIR / "ui_dashboard.png"), Inches(0.4), Inches(1.6), width=Inches(4.5))
    s6.shapes.add_picture(str(ASSETS_DIR / "ui_custom_modal.png"), Inches(5.1), Inches(1.6), width=Inches(4.5))

    # Slide 7: Architecture Diagram
    s7 = prs.slides[6]
    set_body_text(s7.shapes[1], "System Architecture", [], font_size=14)
    s7.shapes[1].height = Inches(0.5)
    s7.shapes.add_picture(str(arch_img), Inches(0.5), Inches(1.55), width=Inches(9.0))

    # Slide 8: Technologies Used
    set_body_text(
        prs.slides[7].shapes[1],
        "Technologies Used in NEXUS",
        [
            "• LLM & Agentic Reasoning: Google Gemini API (gemini-2.0-flash) with response_mime_type='application/json' and deterministic low-temperature prompts.",
            "• Backend & Orchestration: Python 3, FastAPI, Uvicorn, Pydantic v2, asyncio.gather parallel fan-out, google-generativeai, python-dotenv.",
            "• Frontend: Zero-build HTML5, CSS3 Grid/Flexbox, Vanilla JavaScript (fetch API, localStorage, in-browser Gemini REST fallback).",
            "• Audit & State: Session-scoped trace & human decision store (in-memory prototype; Redis/PostgreSQL-ready interface).",
        ],
        font_size=13,
    )

    # Slide 9: Estimated Implementation Cost
    set_body_text(
        prs.slides[8].shapes[1],
        "Estimated Implementation & Operating Cost",
        [
            "• Prototype / Hackathon Cost: $0 infrastructure (runs locally or on free-tier PaaS); Gemini 2.0 Flash API usage < $0.005 per multi-agent incident analysis (5 LLM calls/event).",
            "• Municipal Pilot Scale (10,000 civic events/month):",
            "   - LLM Inference (Gemini 2.0 Flash): ~$15 - $40 / month.",
            "   - Cloud Hosting (FastAPI container + PostgreSQL audit DB): ~$25 - $50 / month.",
            "   - Total Estimated Pilot OpEx: ~$40 - $90 / month.",
        ],
        font_size=13,
    )

    # Slide 10: Snapshots of the Prototype — real live screenshots
    s10 = prs.slides[9]
    set_body_text(s10.shapes[1], "Snapshots of the Prototype (Live Multi-Agent Trace & HITL Gate)", [], font_size=14)
    s10.shapes[1].height = Inches(0.5)
    s10.shapes.add_picture(str(ASSETS_DIR / "ui_analysis.png"), Inches(0.4), Inches(1.6), width=Inches(4.5))
    s10.shapes.add_picture(str(ASSETS_DIR / "ui_hitl_gate.png"), Inches(5.1), Inches(1.6), width=Inches(4.5))

    # Slide 11: Prototype Performance / Benchmarking
    set_body_text(
        prs.slides[10].shapes[1],
        "Prototype Performance & Engineering Benchmarks",
        [
            "• Concurrency Speedup: asyncio.gather parallelizes all 4 specialist agents, reducing reasoning latency from ~4x sequential calls to ~1x slowest specialist + 1 synthesis call.",
            "• Per-Step Observability: Orchestrator instruments each agent with time.perf_counter() and logs latency_ms + total_latency_ms directly into the trace.",
            "• Deterministic Schema Compliance: Low temperature (0.1-0.2) + JSON MIME enforcement eliminates free-text parsing failures.",
            "• Static Verification: Python syntax/bytecode compilation verified across backend/main.py, agents/orchestrator.py, and agents/specialist_agents.py.",
        ],
        font_size=13,
    )

    # Slide 12: Future Development
    set_body_text(
        prs.slides[11].shapes[1],
        "Future Development Roadmap",
        [
            "• Live Sensor & GIS Ingestion: Connect IoT flood gauges, traffic feeds, and substation telemetry via webhooks.",
            "• Persistent Audit & RAG Memory: Store historical incidents in PostgreSQL + vector DB to ground Policy Advisor in past city outcomes.",
            "• Action Execution Connectors: Trigger real SMS gateways (Twilio), dispatch APIs, and municipal ticketing once HITL approves.",
            "• Role-Based Access Control (RBAC): Multi-tier sign-off for Critical escalation events.",
        ],
        font_size=13,
    )

    # Slide 13: GitHub & Demo Video URL
    set_body_text(
        prs.slides[12].shapes[1],
        "GitHub, Demo Video & Deployed Links",
        [
            "• GitHub Repository: [INSERT GITHUB REPO URL]",
            "• Demo Video: [INSERT DEMO VIDEO URL]",
            "• Deployed Live App: [INSERT DEPLOYED APP URL]",
            "",
            "• Local Run Command: uvicorn backend.main:app --reload --port 8000 (serves UI at http://localhost:8000)",
        ],
        font_size=14,
    )

    # Slide 14: Evaluation Alignment & Challenges
    set_body_text(
        prs.slides[13].shapes[1],
        "Hackathon Alignment & Engineering Challenges Solved",
        [
            "• Applied AI & Agentic Intelligence Fit: Autonomous multi-agent orchestration + explainable HITL copilot for 2036 public systems.",
            "• Challenges Overcome:",
            "   1. Multi-Agent Latency: Solved via asyncio.gather parallel fan-out.",
            "   2. Black-Box Trust Gap: Solved via expandable JSON reasoning traces + mandatory human approval gate.",
            "   3. Demo Resilience: Solved via dual-mode frontend (FastAPI backend + in-browser Gemini API fallback).",
        ],
        font_size=13,
    )

    prs.save(str(OUT_DECK))
    print(f"Saved: {OUT_DECK}")


if __name__ == "__main__":
    build_deck()
