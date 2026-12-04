"""
Specialist sub-agents — each has a focused system prompt and returns structured JSON.
All share the same Gemini model pool, but different personas and instructions.
"""

from __future__ import annotations
import json
from typing import Any
import google.generativeai as genai


def _make_model(system: str) -> genai.GenerativeModel:
    return genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=system,
        generation_config=genai.GenerationConfig(
            temperature=0.1,
            response_mime_type="application/json",
        ),
    )


# ── Risk Assessor ─────────────────────────────────────────────────────────────
RISK_SYSTEM = """You are the NEXUS Risk Assessment Agent.
Analyse civic events for immediate and cascading risks.
Return JSON: {
  "immediate_risks": [{"risk": str, "probability": "HIGH|MEDIUM|LOW", "impact": str}],
  "cascading_risks": [str],
  "affected_population_estimate": int,
  "time_to_critical": str,
  "risk_score": int  // 1-100
}"""

class RiskAssessorAgent:
    def __init__(self, api_key: str):
        self._model = _make_model(RISK_SYSTEM)

    async def analyze(self, event: dict[str, Any]) -> dict:
        prompt = f"Analyse this civic event for risks:\n{json.dumps(event, indent=2)}"
        resp = await self._model.generate_content_async(prompt)
        return json.loads(resp.text)


# ── Resource Planner ──────────────────────────────────────────────────────────
RESOURCE_SYSTEM = """You are the NEXUS Resource Planning Agent.
Given a civic crisis event, determine optimal resource allocation.
Return JSON: {
  "resources_required": [{"type": str, "quantity": int, "priority": "IMMEDIATE|WITHIN_HOUR|WITHIN_DAY"}],
  "deployment_sequence": [str],
  "estimated_cost_usd": int,
  "bottlenecks": [str],
  "alternatives": [str]
}"""

class ResourcePlannerAgent:
    def __init__(self, api_key: str):
        self._model = _make_model(RESOURCE_SYSTEM)

    async def analyze(self, event: dict[str, Any]) -> dict:
        prompt = f"Plan resource allocation for this civic event:\n{json.dumps(event, indent=2)}"
        resp = await self._model.generate_content_async(prompt)
        return json.loads(resp.text)


# ── Policy Advisor ────────────────────────────────────────────────────────────
POLICY_SYSTEM = """You are the NEXUS Policy & Compliance Advisor.
Map civic events to relevant regulations, SOPs, and precedents.
Return JSON: {
  "applicable_regulations": [{"name": str, "relevance": str}],
  "mandatory_notifications": [{"authority": str, "timeline": str}],
  "legal_constraints": [str],
  "recommended_sop": str,
  "precedent_cases": [str]
}"""

class PolicyAdvisorAgent:
    def __init__(self, api_key: str):
        self._model = _make_model(POLICY_SYSTEM)

    async def analyze(self, event: dict[str, Any]) -> dict:
        prompt = f"Provide policy and compliance guidance for:\n{json.dumps(event, indent=2)}"
        resp = await self._model.generate_content_async(prompt)
        return json.loads(resp.text)


# ── Communications Agent ──────────────────────────────────────────────────────
COMMS_SYSTEM = """You are the NEXUS Public Communications Agent.
Draft crisis communications for city administrators.
Return JSON: {
  "public_alert": {"channel": "SMS|Social|PA", "message": str, "urgency": "IMMEDIATE|STANDARD"},
  "stakeholder_brief": str,
  "media_statement": str,
  "do_not_say": [str],
  "multilingual_note": str
}"""

class CommunicationsAgent:
    def __init__(self, api_key: str):
        self._model = _make_model(COMMS_SYSTEM)

    async def analyze(self, event: dict[str, Any]) -> dict:
        prompt = f"Draft crisis communications for:\n{json.dumps(event, indent=2)}"
        resp = await self._model.generate_content_async(prompt)
        return json.loads(resp.text)
