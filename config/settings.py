"""
Load Azure AI Foundry connection settings from environment variables.

Agent Framework does not load `.env` automatically — call `load_dotenv()` in main
before importing settings, or export variables in your shell.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Azure AI Foundry endpoints, model deployment names, and optional data sources."""

    project_endpoint: str
    api_key: str | None
    azure_openai_endpoint: str | None
    azure_openai_api_version: str
    default_model: str
    sales_model: str
    customer_model: str
    revenue_model: str
    manager_model: str
    # Optional grounding sources (see tools/business_data_tools.py)
    data_file_path: str | None
    sqlite_path: str | None
    api_base_url: str | None

    @property
    def data_tools_enabled(self) -> bool:
        return bool(self.data_file_path or self.sqlite_path or self.api_base_url)


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise ValueError(
            f"Missing required environment variable: {name}. "
            f"Copy .env.example to .env and set your Foundry project values."
        )
    return value


def _optional(name: str) -> str | None:
    value = os.environ.get(name, "").strip()
    return value or None


def get_settings() -> Settings:
    """Read Foundry configuration; optional per-agent model overrides fall back to FOUNDRY_MODEL."""
    default_model = _require("FOUNDRY_MODEL")
    return Settings(
        project_endpoint=_require("FOUNDRY_PROJECT_ENDPOINT"),
        api_key=_optional("FOUNDRY_API_KEY"),
        azure_openai_endpoint=_optional("AZURE_OPENAI_ENDPOINT"),
        azure_openai_api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "preview").strip()
        or "preview",
        default_model=default_model,
        sales_model=os.environ.get("FOUNDRY_SALES_MODEL", default_model),
        customer_model=os.environ.get("FOUNDRY_CUSTOMER_MODEL", default_model),
        revenue_model=os.environ.get("FOUNDRY_REVENUE_MODEL", default_model),
        manager_model=os.environ.get("FOUNDRY_MANAGER_MODEL", default_model),
        data_file_path=_optional("DATA_FILE_PATH"),
        sqlite_path=_optional("BUSINESS_SQLITE_PATH"),
        api_base_url=_optional("BUSINESS_API_BASE_URL"),
    )
