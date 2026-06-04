"""
BusinessAnalysisManager — Concurrent Orchestration manager.

Uses Microsoft Agent Framework ConcurrentBuilder to:
1. Fan out the same business request to Sales, Customer, and Revenue agents in parallel
2. Fan in their responses via a custom aggregator
3. Synthesize a single executive business report with required sections
"""

from __future__ import annotations

from typing import Any

from agent_framework import Message
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import ConcurrentBuilder

from agents.customer_analysis_agent import CustomerAnalysisAgent
from agents.foundry_client import create_foundry_client
from agents.revenue_analysis_agent import RevenueAnalysisAgent
from agents.sales_analysis_agent import SalesAnalysisAgent
from config.settings import Settings
from tools.business_data_tools import AgentTools, build_agent_tools

EXECUTIVE_REPORT_SYSTEM_PROMPT = """You are an executive business analyst and chief of staff.

You receive parallel analyses from three specialist agents (sales, customer, revenue).
Synthesize them into ONE cohesive executive business report in markdown.

Required sections (use these exact level-2 headings):
## Executive Summary
## Sales Analysis
## Customer Analysis
## Revenue Analysis
## Risks
## Opportunities
## Recommendations
## Action Plan

Guidelines:
- Integrate insights across domains; resolve contradictions explicitly.
- Risks and Opportunities must draw from all three analyses.
- Recommendations: 5–8 prioritized, specific items.
- Action Plan: numbered steps with owner role, timeframe, and success metric.
- Be concise but substantive; use bullets and tables where helpful.
- Do not invent precise financial figures unless they appeared in the specialist inputs."""


class BusinessAnalysisManager:
    """
    Orchestrates concurrent specialist agents and aggregates results into an executive report.

    Pattern: ConcurrentBuilder fan-out → parallel agent runs → custom aggregator fan-in.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

        # Step 1: Create Foundry clients (shared endpoint; per-role model deployment optional)
        self._sales_client = create_foundry_client(settings, settings.sales_model)
        self._customer_client = create_foundry_client(settings, settings.customer_model)
        self._revenue_client = create_foundry_client(settings, settings.revenue_model)
        self._manager_client = create_foundry_client(settings, settings.manager_model)

        # Step 2: One data source per specialist (file / SQL / API) — not shared across agents
        self._agent_tools: AgentTools = build_agent_tools(settings)

        # Step 3: Instantiate specialized agents (each gets only its own tool)
        self._sales_agent = SalesAnalysisAgent.create(
            self._sales_client,
            tools=self._agent_tools.sales or None,
        )
        self._customer_agent = CustomerAnalysisAgent.create(
            self._customer_client,
            tools=self._agent_tools.customer or None,
        )
        self._revenue_agent = RevenueAnalysisAgent.create(
            self._revenue_client,
            tools=self._agent_tools.revenue or None,
        )

        # Step 4: Build ConcurrentBuilder workflow with custom executive-report aggregator
        self._workflow = (
            ConcurrentBuilder(
                participants=[
                    self._sales_agent,
                    self._customer_agent,
                    self._revenue_agent,
                ],
                # Surface each specialist's output as intermediate events when streaming
                intermediate_output_from=[
                    self._sales_agent,
                    self._customer_agent,
                    self._revenue_agent,
                ],
            )
            .with_aggregator(self._aggregate_executive_report)
            .build()
        )

    async def _aggregate_executive_report(self, results: list[Any]) -> str:
        """
        Custom aggregator: collect parallel AgentExecutorResponse objects and
        synthesize the final executive report via the manager Foundry client.
        """
        specialist_sections: list[str] = []

        for result in results:
            agent_name = getattr(result, "executor_id", "specialist")
            try:
                messages = getattr(result.agent_response, "messages", [])
                final_text = (
                    messages[-1].text
                    if messages and hasattr(messages[-1], "text")
                    else "(no content)"
                )
            except Exception as exc:  # noqa: BLE001 — preserve partial results
                final_text = f"(error: {type(exc).__name__}: {exc})"
            specialist_sections.append(f"### {agent_name}\n\n{final_text}")

        combined_expert_output = "\n\n---\n\n".join(specialist_sections)

        system_msg = Message("system", contents=[EXECUTIVE_REPORT_SYSTEM_PROMPT])
        user_msg = Message(
            "user",
            contents=[
                "Synthesize the following specialist analyses into the executive report:\n\n"
                f"{combined_expert_output}"
            ],
        )

        response = await self._manager_client.get_response([system_msg, user_msg])
        return response.messages[-1].text if response.messages else ""

    async def run_analysis(self, business_request: str, *, stream: bool = False) -> str:
        """
        Execute concurrent orchestration for the given business analysis request.

        When stream=False (default), waits for completion and returns the executive report.
        When stream=True, prints specialist intermediate updates to stdout, then returns the report.
        """
        if not stream:
            events = await self._workflow.run(business_request)
            outputs = events.get_outputs()
            return outputs[0] if outputs else ""

        # Streaming: show each specialist's progress, then the aggregated report
        from agent_framework import AgentResponseUpdate

        report: str | None = None
        last_author: str | None = None

        async for event in self._workflow.run(business_request, stream=True):
            if event.type == "intermediate" and isinstance(event.data, AgentResponseUpdate):
                update = event.data
                author = update.author_name or "agent"
                if author != last_author:
                    if last_author is not None:
                        print()
                    print(f"\n--- {author} (streaming) ---\n", flush=True)
                    last_author = author
                if update.text:
                    print(update.text, end="", flush=True)
            elif event.type == "output":
                report = event.data if isinstance(event.data, str) else str(event.data)

        if last_author is not None:
            print("\n")
        return report or ""
