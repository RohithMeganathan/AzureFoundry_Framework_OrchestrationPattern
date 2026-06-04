"""
Chat client factory for Azure AI Foundry / Azure OpenAI.

Authentication:
  - FOUNDRY_API_KEY set → OpenAIChatClient + AZURE_OPENAI_ENDPOINT (API key auth)
  - Otherwise → FoundryChatClient + AzureCliCredential (run `az login`)

Note: FoundryChatClient requires a token credential (get_token). API keys must use
the Azure OpenAI endpoint path below, not AzureKeyCredential on FoundryChatClient.
"""

from __future__ import annotations

from typing import Any

from azure.identity import AzureCliCredential
from agent_framework.foundry import FoundryChatClient
from agent_framework.openai import OpenAIChatClient

from config.settings import Settings


def create_foundry_client(settings: Settings, model: str) -> Any:
    """Return a chat client compatible with Agent(client=...)."""
    if settings.api_key:
        if not settings.azure_openai_endpoint:
            raise ValueError(
                "AZURE_OPENAI_ENDPOINT is required when FOUNDRY_API_KEY is set. "
                "Example: https://your-resource.openai.azure.com/openai/v1"
            )
        endpoint = settings.azure_openai_endpoint.rstrip("/")
        # OpenAIChatClient appends /openai/v1 itself — do not include it on azure_endpoint
        if endpoint.endswith("/openai/v1"):
            endpoint = endpoint[: -len("/openai/v1")]

        return OpenAIChatClient(
            model=model,
            api_key=settings.api_key,
            azure_endpoint=endpoint,
            api_version=settings.azure_openai_api_version,
        )

    return FoundryChatClient(
        project_endpoint=settings.project_endpoint,
        model=model,
        credential=AzureCliCredential(),
    )
