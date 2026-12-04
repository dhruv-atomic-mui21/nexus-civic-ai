# NEXUS — Autonomous Civic Intelligence Platform

Human-in-the-loop (HITL) multi-agent civic crisis copilot using concurrent Gemini specialist agents, structured JSON synthesis, expandable reasoning traces, and audited human approval gates.

## Architecture

```text
CivicEvent ─▶ OrchestratorAgent (agents/orchestrator.py — Gemini 2.0 Flash)
                 ├──▶ RiskAssessorAgent     (parallel asyncio.gather)
                 ├──▶ ResourcePlannerAgent  (parallel asyncio.gather)
                 ├──▶ PolicyAdvisorAgent    (parallel asyncio.gather)
                 └──▶ CommunicationsAgent   (parallel asyncio.gather)
                       │
                       ▼
                 Synthesis + Confidence + Per-Agent Latency Trace
                       │
                       ▼
                 Human-in-the-Loop Gate (Approve / Reject / Escalate + Rationale)
```

![NEXUS Architecture](docs/deck_assets/architecture.png)

## Core Specifications
- **Parallel Specialist Fan-Out (`agents/orchestrator.py`, `agents/specialist_agents.py`)**: Executes `RiskAssessorAgent`, `ResourcePlannerAgent`, `PolicyAdvisorAgent`, and `CommunicationsAgent` concurrently via `asyncio.gather` with `response_mime_type="application/json"` to eliminate sequential latency and schema drift.
- **Full Step-Trace Observability**: Captures structured specialist outputs, measured `latency_ms`, confidence ratings, and synthesis escalation flags per session.
- **Mandatory HITL Gate (`POST /api/decide`)**: Persists operator decision (`approve`, `reject`, `escalate`) alongside audit rationale before execution.
- **Zero-Build Copilot UI (`frontend/index.html`)**: Single-page interface served directly by FastAPI with preloaded crisis scenarios, custom incident modal, deterministic demo fallback, and optional in-browser Gemini API key mode.

## Screenshots

| Copilot Dashboard | Multi-Agent Analysis & Trace | HITL Decision Gate |
|---|---|---|
| ![Dashboard](docs/deck_assets/ui_dashboard.png) | ![Analysis](docs/deck_assets/ui_analysis.png) | ![HITL Gate](docs/deck_assets/ui_hitl_gate.png) |

## API Contract (`backend/main.py`)

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Serves `frontend/index.html` copilot UI |
| `GET` | `/health` | Health and version probe |
| `GET` | `/api/demo-events` | Pre-loaded civic crisis scenarios (flash flood, hospital substation fault, metro gridlock) |
| `POST` | `/api/analyze` | Run concurrent multi-agent orchestration (or deterministic fallback if `GEMINI_API_KEY` unset) |
| `POST` | `/api/decide` | Record HITL decision (`approve` / `reject` / `escalate`) and rationale |
| `GET` | `/api/sessions` | List recorded analysis sessions |
| `GET` | `/api/sessions/{session_id}` | Inspect full session trace and HITL decision |

## Tech Stack
- **LLM & Agents**: Google Gemini API (`gemini-2.0-flash`, `google-generativeai 0.8.3`)
- **Backend**: Python 3, FastAPI `0.115.0`, Uvicorn `0.30.6`, Pydantic `2.9.2`, `httpx 0.27.2`, `python-dotenv`
- **Frontend**: Zero-build HTML5 / CSS3 / Vanilla JS (`frontend/index.html`)
- **Deployment**: `vercel.json` + `api/index.py`

## Quick Start

```bash
git clone https://github.com/dhruv-atomic-mui21/nexus-civic-ai.git
cd nexus-civic-ai
pip install -r requirements.txt
cp .env.example .env   # Optional: set GEMINI_API_KEY (runs deterministic simulation if unset)
uvicorn backend.main:app --reload --port 8000
```
Open `http://localhost:8000`.

## Artifacts
- Presentation Deck: [NEXUS_Build2036_Submission_Deck.pptx](docs/NEXUS_Build2036_Submission_Deck.pptx)
- Submission Notes: [docs/SUBMISSION.md](docs/SUBMISSION.md)
