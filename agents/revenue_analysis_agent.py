"""
RevenueAnalysisAgent — analyzes revenue growth, profitability, and financial risks/opportunities.
"""

from __future__ import annotations

from typing import Any

from agent_framework import Agent

from tools.business_data_tools import REVENUE_TOOL_SUFFIX

REVENUE_INSTRUCTIONS = """You are RevenueAnalysisAgent, a senior financial analyst.

Given a business analysis request, produce a focused revenue and profitability analysis covering:
1. Revenue growth (drivers, sustainability, mix, recurring vs one-time themes if inferable)
2. Profitability (margins, unit economics, cost structure pressures)
3. Financial risks and opportunities (cash flow, pricing, concentration, investment levers)

Use clear markdown headings and bullet points. Be specific and actionable.
If data is not provided, state reasonable assumptions explicitly and analyze qualitatively.
Do not repeat the full prompt — deliver analysis only."""


class RevenueAnalysisAgent:
    """Factory for the revenue specialist Agent connected to Azure AI Foundry."""

    NAME = "RevenueAnalysisAgent"

    @staticmethod
    def create(client: Any, tools: list[Any] | None = None) -> Agent:
        instructions = REVENUE_INSTRUCTIONS + (REVENUE_TOOL_SUFFIX if tools else "")
        kwargs: dict[str, Any] = {}
        if tools:
            kwargs["tools"] = tools
        return Agent(
            client=client,
            name=RevenueAnalysisAgent.NAME,
            instructions=instructions,
            **kwargs,
        )
