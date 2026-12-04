"""
OrchestratorAgent — Planner that routes a civic event to specialist sub-agents,
collects their analyses, and synthesises a final recommendation with full trace.
"""

from __future__ import annotations
import asyncio, json, time
from typing import Any
import google.generativeai as genai

from agents.specialist_agents import (
    RiskAssessorAgent,
    ResourcePlannerAgent,
    PolicyAdvisorAgent,
    CommunicationsAgent,
)

ORCHESTRATOR_SYSTEM = """You are NEXUS Orchestrator — the central planner for a civic crisis intelligence system.
Your role:
1. Analyse the incoming civic event.
2. Decide which specialist agents to invoke (risk, resource, policy, communications).
3. Synthesise their outputs into a single, structured recommendation for a human administrator.
4. Be concise, factual, and always flag confidence level (HIGH/MEDIUM/LOW).
Return JSON only. Schema:
{
  "agents_invoked": ["risk", "resource", "policy", "comms"],
  "synthesis": "<2-3 sentence summary>",
  "recommendation": {
    "primary_action": "<action>",
    "secondary_actions": ["<action1>", "<action2>"],
    "escalation_required": true/false,
    "confidence": "HIGH|MEDIUM|LOW",
    "estimated_impact": "<quantified if possible>"
  }
}"""


class OrchestratorAgent:
    def __init__(self, api_key: str):
        self.model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            system_instruction=ORCHESTRATOR_SYSTEM,
            generation_config=genai.GenerationConfig(
                temperature=0.2,
                response_mime_type="application/json",
            ),
        )
        self.specialists = {
            "risk": RiskAssessorAgent(api_key),
            "resource": ResourcePlannerAgent(api_key),
            "policy": PolicyAdvisorAgent(api_key),
            "comms": CommunicationsAgent(api_key),
        }

    async def run(self, event: dict[str, Any]) -> dict[str, Any]:
        trace: list[dict] = []
        t0 = time.perf_counter()

        # Step 1 — Orchestrator decides which agents to call
        trace.append({
            "agent": "orchestrator",
            "step": "routing",
            "input": event,
            "timestamp": time.time(),
        })

        # Run all 4 specialists in parallel (async)
        async def _run_specialist(name: str, agent: Any) -> tuple[str, dict, int]:
            t_start = time.perf_counter()
            output = await agent.analyze(event)
            latency_ms = round((time.perf_counter() - t_start) * 1000)
            return name, output, latency_ms

        specialist_outputs = await asyncio.gather(
            *(_run_specialist(name, agent) for name, agent in self.specialists.items())
        )
        results = {}
        for name, output, latency_ms in specialist_outputs:
            results[name] = output
            trace.append({
                "agent": name,
                "step": "analysis",
                "output": output,
                "latency_ms": latency_ms,
                "timestamp": time.time(),
            })

        # Step 2 — Synthesise
        synthesis_prompt = f"""
Event: {json.dumps(event, indent=2)}

Specialist Analyses:
- Risk Assessor: {json.dumps(results['risk'])}
- Resource Planner: {json.dumps(results['resource'])}
- Policy Advisor: {json.dumps(results['policy'])}
- Communications: {json.dumps(results['comms'])}

Synthesise and produce the final recommendation JSON.
"""
        response = await self.model.generate_content_async(synthesis_prompt)
        synthesis = json.loads(response.text)

        trace.append({
            "agent": "orchestrator",
            "step": "synthesis",
            "output": synthesis,
            "total_latency_ms": round((time.perf_counter() - t0) * 1000),
            "timestamp": time.time(),
        })

        return {
            "trace": trace,
            "recommendation": synthesis,
        }
