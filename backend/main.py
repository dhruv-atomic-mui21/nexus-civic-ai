"""
NEXUS — Autonomous Civic Intelligence Platform
FastAPI backend: orchestrates planner + specialist sub-agents via Gemini API
Human-in-the-loop with full step-trace audit log.
"""

from __future__ import annotations
import os, json, time, uuid
from pathlib import Path
from typing import Any
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import google.generativeai as genai

from agents.orchestrator import OrchestratorAgent

load_dotenv()

# ── Config ────────────────────────────────────────────────────────────────────
API_KEY = os.getenv("GEMINI_API_KEY", "")
if API_KEY:
    genai.configure(api_key=API_KEY)

FRONTEND_INDEX = Path(__file__).resolve().parent.parent / "frontend" / "index.html"

app = FastAPI(title="NEXUS API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store (replace with Redis / DB in prod)
SESSIONS: dict[str, dict] = {}

# ── Schemas ───────────────────────────────────────────────────────────────────
class CivicEvent(BaseModel):
    title: str
    description: str
    location: str
    severity: str                # low | medium | high | critical
    category: str                # flood | traffic | infrastructure | health | security
    metadata: dict[str, Any] = {}

class DecisionRequest(BaseModel):
    session_id: str
    human_choice: str            # "approve" | "reject" | "escalate"
    rationale: str = ""

# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
def serve_ui():
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)
    return {"status": "ok", "message": "NEXUS API running"}


@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}


def _simulated_analysis(event: dict[str, Any]) -> dict[str, Any]:
    """Deterministic fallback when GEMINI_API_KEY is not configured (e.g. demo preview)."""
    pop = event.get("metadata", {}).get("affected_population", 10000)
    sev = event.get("severity", "high").upper()
    risk_score = {"CRITICAL": 91, "HIGH": 78, "MEDIUM": 54, "LOW": 28}.get(sev, 65)
    title = event.get("title", "Civic Event")
    loc = event.get("location", "Metro City")

    risk_out = {
        "immediate_risks": [
            {"risk": f"Primary impact in {loc}", "probability": "HIGH", "impact": "Service disruption & safety hazard"},
            {"risk": "Secondary infrastructure overload", "probability": "MEDIUM", "impact": "Cascading delays"},
        ],
        "cascading_risks": ["Emergency response congestion", "Utility outage propagation"],
        "affected_population_estimate": pop,
        "time_to_critical": "45 mins" if sev == "CRITICAL" else "2 hours",
        "risk_score": risk_score,
    }
    resource_out = {
        "resources_required": [
            {"type": "Rapid Response Units", "quantity": 6, "priority": "IMMEDIATE"},
            {"type": "Mobile Command & Pumps", "quantity": 4, "priority": "WITHIN_HOUR"},
            {"type": "Traffic Diversion Crew", "quantity": 3, "priority": "WITHIN_HOUR"},
        ],
        "deployment_sequence": ["Isolate hazard zone", "Deploy rapid response units", "Establish perimeter diversions"],
        "estimated_cost_usd": 42000,
        "bottlenecks": ["Peak-hour road access", "Backup generator fuel"],
        "alternatives": ["Mutual-aid units from adjacent zone"],
    }
    policy_out = {
        "applicable_regulations": [{"name": "Civic Emergency SOP-04", "relevance": "Mandatory rapid containment"}],
        "mandatory_notifications": [{"authority": "Municipal Emergency Ops Center", "timeline": "Immediate (<15 min)"}],
        "legal_constraints": ["Public alert authorization required"],
        "recommended_sop": "Activate Zone-B Emergency Response Protocol & issue targeted SMS alert",
        "precedent_cases": ["2024 Sector 4 Containment Drill"],
    }
    comms_out = {
        "public_alert": {
            "channel": "SMS",
            "message": f"[NEXUS ALERT] {title} at {loc}. Avoid affected corridors; emergency crews deployed.",
            "urgency": "IMMEDIATE" if sev in ("CRITICAL", "HIGH") else "STANDARD",
        },
        "stakeholder_brief": f"Coordinated response initiated for {title}.",
        "media_statement": "City response teams are actively managing the incident with zero-delay coordination.",
        "do_not_say": ["Unverified casualty figures"],
        "multilingual_note": "Broadcast in English & local regional languages",
    }
    synthesis = {
        "agents_invoked": ["risk", "resource", "policy", "comms"],
        "synthesis": f"[Demo Simulation] Four specialist agents analysed '{title}' at {loc}. Immediate containment and targeted public alerting are recommended.",
        "recommendation": {
            "primary_action": f"Deploy 6 Rapid Response Units to {loc} and issue immediate SMS alert",
            "secondary_actions": [
                "Notify Municipal Emergency Ops Center within 15 minutes",
                "Stage 4 Mobile Command units & establish perimeter traffic diversions",
            ],
            "escalation_required": sev in ("CRITICAL", "HIGH"),
            "confidence": "HIGH",
            "estimated_impact": f"Mitigates disruption for ~{pop:,} residents within 45–60 minutes",
        },
    }
    now = time.time()
    trace = [
        {"agent": "orchestrator", "step": "routing", "input": event, "timestamp": now},
        {"agent": "risk", "step": "analysis", "output": risk_out, "latency_ms": 412, "timestamp": now},
        {"agent": "resource", "step": "analysis", "output": resource_out, "latency_ms": 485, "timestamp": now},
        {"agent": "policy", "step": "analysis", "output": policy_out, "latency_ms": 390, "timestamp": now},
        {"agent": "comms", "step": "analysis", "output": comms_out, "latency_ms": 440, "timestamp": now},
        {"agent": "orchestrator", "step": "synthesis", "output": synthesis, "total_latency_ms": 640, "timestamp": now},
    ]
    return {"trace": trace, "recommendation": synthesis, "demo_mode": True}


@app.post("/api/analyze")
async def analyze_event(event: CivicEvent):
    """
    Kick off the multi-agent reasoning pipeline for a civic event.
    Returns session_id + full reasoning trace + recommendation.
    """
    session_id = str(uuid.uuid4())
    if not API_KEY:
        result = _simulated_analysis(event.model_dump())
    else:
        orchestrator = OrchestratorAgent(api_key=API_KEY)
        result = await orchestrator.run(event.model_dump())

    SESSIONS[session_id] = {
        "event": event.model_dump(),
        "trace": result["trace"],
        "recommendation": result["recommendation"],
        "status": "awaiting_human",
        "created_at": time.time(),
    }

    return {
        "session_id": session_id,
        "trace": result["trace"],
        "recommendation": result["recommendation"],
        "demo_mode": result.get("demo_mode", False),
    }


@app.post("/api/decide")
async def human_decision(req: DecisionRequest):
    """
    Human-in-the-loop decision endpoint.
    Records approval / rejection / escalation with rationale.
    """
    session = SESSIONS.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session["human_decision"] = {
        "choice": req.human_choice,
        "rationale": req.rationale,
        "decided_at": time.time(),
    }
    session["status"] = "decided"

    # Optionally: trigger downstream action agents here
    return {
        "session_id": req.session_id,
        "status": "recorded",
        "summary": f"Decision '{req.human_choice}' logged for event: {session['event']['title']}",
    }


@app.get("/api/sessions")
def list_sessions():
    return [
        {
            "session_id": sid,
            "title": s["event"]["title"],
            "severity": s["event"]["severity"],
            "status": s["status"],
            "created_at": s["created_at"],
        }
        for sid, s in SESSIONS.items()
    ]


@app.get("/api/sessions/{session_id}")
def get_session(session_id: str):
    session = SESSIONS.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.get("/api/demo-events")
def demo_events():
    """Pre-loaded demo scenarios for judges."""
    return DEMO_EVENTS


# ── Demo Scenarios ─────────────────────────────────────────────────────────────
DEMO_EVENTS = [
    {
        "title": "Flash Flood Warning — Sector 7 Drainage Failure",
        "description": "Water level in Sector 7 stormwater drain has exceeded 85% capacity. 3 residential blocks at risk. Rainfall forecast: 40mm/hr for next 6 hours.",
        "location": "Sector 7, Zone B, Metro City",
        "severity": "critical",
        "category": "flood",
        "metadata": {"affected_population": 12000, "drain_capacity_pct": 87, "rainfall_forecast_mm": 40}
    },
    {
        "title": "Power Grid Instability — Hospital District",
        "description": "Transformer substation T-14 showing voltage irregularities. 3 hospitals and 1 dialysis center on affected grid.",
        "location": "Hospital District, North Metro",
        "severity": "high",
        "category": "infrastructure",
        "metadata": {"hospitals_affected": 3, "substation_id": "T-14", "voltage_variance_pct": 12}
    },
    {
        "title": "Mass Transit Gridlock — Peak Hour Failure",
        "description": "Signal failure on Metro Line 2 between Central and East Terminal. 50,000 daily commuters diverted to road network.",
        "location": "Metro Line 2, Central–East Corridor",
        "severity": "medium",
        "category": "traffic",
        "metadata": {"daily_ridership": 50000, "alternate_routes": 2, "incident_type": "signal_failure"}
    },
]
