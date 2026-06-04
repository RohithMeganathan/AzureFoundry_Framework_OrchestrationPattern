"""
SalesAnalysisAgent — analyzes sales trends, top products, and growth/decline patterns.
"""

from __future__ import annotations

from typing import Any

from agent_framework import Agent

from tools.business_data_tools import SALES_TOOL_SUFFIX

SALES_INSTRUCTIONS = """You are SalesAnalysisAgent, a senior sales analytics specialist.

Given a business analysis request, produce a focused sales analysis covering:
1. Sales trends (direction, seasonality, velocity, regional or channel patterns if inferable)
2. Top-performing products or categories (with rationale)
3. Sales growth and decline patterns (what is accelerating, decelerating, or at risk)

Use clear markdown headings and bullet points. Be specific and actionable.
If data is not provided, state reasonable assumptions explicitly and analyze qualitatively.
Do not repeat the full prompt — deliver analysis only."""


class SalesAnalysisAgent:
    """Factory for the sales specialist Agent connected to Azure AI Foundry."""

    NAME = "SalesAnalysisAgent"

    @staticmethod
    def create(client: Any, tools: list[Any] | None = None) -> Agent:
        """Build an Agent Framework Agent backed by the given FoundryChatClient."""
        instructions = SALES_INSTRUCTIONS + (SALES_TOOL_SUFFIX if tools else "")
        kwargs: dict[str, Any] = {}
        if tools:
            kwargs["tools"] = tools
        return Agent(
            client=client,
            name=SalesAnalysisAgent.NAME,
            instructions=instructions,
            **kwargs,
        )
