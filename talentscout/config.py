"""Application configuration helpers."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .constants import DEFAULT_MODEL


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration loaded from environment variables or Streamlit secrets."""

    anthropic_api_key: str | None
    anthropic_model: str
    llm_enabled: bool


def _read_secret(secrets: Any, name: str) -> str | None:
    if secrets is None:
        return None
    try:
        value = secrets.get(name)
    except Exception:
        return None
    return str(value).strip() if value else None


def _read_dotenv(name: str, path: Path | None = None) -> str | None:
    dotenv_path = path or Path.cwd() / ".env"
    if not dotenv_path.exists():
        return None
    try:
        lines = dotenv_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        if key.strip() == name:
            return value.strip().strip('"').strip("'") or None
    return None


def _usable_api_key(api_key: str | None) -> bool:
    if not api_key:
        return False
    lowered = api_key.strip().lower()
    placeholder_markers = {"sk-ant-your-key", "your-key", "replace-me", "changeme"}
    return lowered not in placeholder_markers and not lowered.endswith("your-key")


def load_config(secrets: Any = None) -> AppConfig:
    """Load config without failing when Streamlit secrets are absent."""

    api_key = (
        os.getenv("ANTHROPIC_API_KEY")
        or _read_secret(secrets, "ANTHROPIC_API_KEY")
        or _read_dotenv("ANTHROPIC_API_KEY")
    )
    model = (
        os.getenv("ANTHROPIC_MODEL")
        or _read_secret(secrets, "ANTHROPIC_MODEL")
        or _read_dotenv("ANTHROPIC_MODEL")
        or DEFAULT_MODEL
    )
    llm_disabled = (
        (
            os.getenv("TALENTSCOUT_DISABLE_LLM")
            or _read_secret(secrets, "TALENTSCOUT_DISABLE_LLM")
            or _read_dotenv("TALENTSCOUT_DISABLE_LLM")
            or ""
        )
        .strip()
        .lower()
    )
    llm_enabled = _usable_api_key(api_key) and llm_disabled not in {"1", "true", "yes"}

    return AppConfig(
        anthropic_api_key=api_key,
        anthropic_model=model,
        llm_enabled=llm_enabled,
    )
