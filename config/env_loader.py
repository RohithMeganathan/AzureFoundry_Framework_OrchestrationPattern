"""
Load configuration from .env (non-secrets) and an optional secrets file (API keys).

Load order:
  1. `.env` in the project root (safe to keep endpoints, model names, paths)
  2. Secrets file — path from `SECRETS_FILE_PATH` in `.env` or env var (default: secrets/secrets.txt)
     Values in the secrets file override `.env` when the same key is set.

Secrets file format (same as .env):
  KEY=value
  # comments allowed
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SECRETS_RELATIVE = Path("secrets") / "secrets.txt"


def resolve_secrets_path(project_root: Path | None = None) -> Path:
    """Resolve secrets file path from SECRETS_FILE_PATH or the default location."""
    root = project_root or PROJECT_ROOT
    raw = os.environ.get("SECRETS_FILE_PATH", "").strip()
    if not raw:
        return root / DEFAULT_SECRETS_RELATIVE
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = root / candidate
    return candidate.resolve()


def load_secrets_file(path: Path, *, override: bool = True) -> bool:
    """
    Load KEY=value pairs from a text file into os.environ.

    Returns True if the file existed and was loaded.
    """
    if not path.is_file():
        return False
    load_dotenv(dotenv_path=path, override=override)
    return True


def load_configuration(project_root: Path | None = None) -> Path | None:
    """
    Load `.env` then the secrets file.

    Returns the secrets path if loaded, else None.
    """
    root = project_root or PROJECT_ROOT
    env_file = root / ".env"
    if env_file.is_file():
        load_dotenv(dotenv_path=env_file, override=False)

    secrets_path = resolve_secrets_path(root)
    if load_secrets_file(secrets_path, override=True):
        return secrets_path
    return None
