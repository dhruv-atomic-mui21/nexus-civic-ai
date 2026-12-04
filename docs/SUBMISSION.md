# NEXUS — Submission Copy (`build2036`)

## Prototype Brief (631 / 1024 chars)
NEXUS is a human-in-the-loop multi-agent civic intelligence copilot built for urban crisis decision-making by 2036. When a civic incident arrives (flash floods, grid instability, transit failures, or custom events), an Orchestrator Agent fans out concurrently to four specialist LLM agents: Risk Assessor, Resource Planner, Policy Advisor, and Communications. Each agent returns strict JSON analysis with measured latency, which the Orchestrator synthesises into a confidence-scored action plan and escalation flag. City administrators inspect the full expandable reasoning trace and approve, reject, or escalate with an audit-logged rationale before execution.

## Tech Stack (462 / 1024 chars)
- LLM & Reasoning: Google Gemini API (`gemini-2.0-flash`) with `response_mime_type="application/json"` and low-temperature deterministic system prompts
- Backend & Orchestration: Python 3, FastAPI, Uvicorn, Pydantic v2, `asyncio.gather` parallel agent fan-out, `google-generativeai`, `python-dotenv`
- Frontend: Zero-build HTML5 / CSS3 / Vanilla JS single-page copilot dashboard with live agent pipeline visualization, trace inspector, and in-browser Gemini API fallback

## Challenges & Solutions
- **Latency of sequential multi-agent chains:** Replaced sequential calls with `asyncio.gather` concurrent specialist execution (`OrchestratorAgent.run`), cutting end-to-end reasoning time to the slowest single specialist + synthesis.
- **Opaque AI recommendations in public systems:** Every decision surfaces an expandable step-by-step JSON reasoning trace with per-agent latency (`latency_ms`), confidence level (`HIGH`/`MEDIUM`/`LOW`), and mandatory Human-in-the-Loop (HITL) approval/rejection/escalation with rationale logging.
- **Schema drift across specialist outputs:** Enforced structured JSON output via Gemini `response_mime_type="application/json"` and typed specialist prompts.
