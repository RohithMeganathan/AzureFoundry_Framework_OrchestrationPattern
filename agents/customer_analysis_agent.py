"""
CustomerAnalysisAgent — analyzes acquisition, retention/churn, and customer segments.
"""

from __future__ import annotations

from typing import Any

from agent_framework import Agent

from tools.business_data_tools import CUSTOMER_TOOL_SUFFIX

CUSTOMER_INSTRUCTIONS = """You are CustomerAnalysisAgent, a senior customer insights analyst.

Given a business analysis request, produce a focused customer analysis covering:
1. Customer acquisition (channels, efficiency, cohort quality, cost drivers if inferable)
2. Retention and churn (drivers, at-risk segments, leading indicators)
3. Customer segments and behavior patterns (personas, usage, lifetime value themes)

Use clear markdown headings and bullet points. Be specific and actionable.
If data is not provided, state reasonable assumptions explicitly and analyze qualitatively.
Do not repeat the full prompt — deliver analysis only."""


class CustomerAnalysisAgent:
    """Factory for the customer specialist Agent connected to Azure AI Foundry."""

    NAME = "CustomerAnalysisAgent"

    @staticmethod
    def create(client: Any, tools: list[Any] | None = None) -> Agent:
        instructions = CUSTOMER_INSTRUCTIONS + (CUSTOMER_TOOL_SUFFIX if tools else "")
        kwargs: dict[str, Any] = {}
        if tools:
            kwargs["tools"] = tools
        return Agent(
            client=client,
            name=CustomerAnalysisAgent.NAME,
            instructions=instructions,
            **kwargs,
        )
