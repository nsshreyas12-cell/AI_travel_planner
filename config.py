"""
config.py
---------
Centralized configuration loader for Wanderly.

Reads settings from (in priority order):
1. Streamlit `st.secrets` (used on Streamlit Community Cloud)
2. Environment variables / `.env` file (used for local development)

No API keys or secrets are ever hardcoded in source. If no key is found,
`AI_DEMO_MODE` is automatically enabled so the app still runs using
realistic mocked output instead of crashing.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load .env for local development (no-op if the file doesn't exist)
load_dotenv()


def _get_secret(key: str, default: str | None = None) -> str | None:
    """Fetch a config value from st.secrets first, then environment variables."""
    # Import streamlit lazily so config.py can be imported by plain-Python
    # tests without requiring Streamlit to be installed/running.
    try:
        import streamlit as st

        if hasattr(st, "secrets") and key in st.secrets:
            return st.secrets[key]
    except Exception:
        # st.secrets raises if no secrets.toml exists locally; that's fine.
        pass
    return os.getenv(key, default)


@dataclass(frozen=True)
class Settings:
    groq_api_key: str | None = None
    model_name: str = "llama-3.3-70b-versatile"
    request_timeout_seconds: int = 45
    max_retries: int = 1
    demo_mode: bool = False
    app_name: str = "Wanderly"
    anthropic_api_key: str | None = None

    def __post_init__(self):
        if not self.groq_api_key and self.anthropic_api_key:
            object.__setattr__(self, "groq_api_key", self.anthropic_api_key)
        elif not self.anthropic_api_key and self.groq_api_key:
            object.__setattr__(self, "anthropic_api_key", self.groq_api_key)


def load_settings() -> Settings:
    api_key = _get_secret("GROQ_API_KEY") or _get_secret("ANTHROPIC_API_KEY")
    model_name = _get_secret("TRIPGENIE_MODEL", "llama-3.3-70b-versatile") or "llama-3.3-70b-versatile"
    timeout_raw = _get_secret("TRIPGENIE_TIMEOUT_SECONDS", "45") or "45"
    retries_raw = _get_secret("TRIPGENIE_MAX_RETRIES", "1") or "1"

    try:
        timeout_seconds = int(timeout_raw)
    except ValueError:
        timeout_seconds = 45

    try:
        max_retries = int(retries_raw)
    except ValueError:
        max_retries = 1

    # Demo mode kicks in automatically when no API key is configured, OR
    # when explicitly forced via TRIPGENIE_DEMO_MODE=true (useful for tests/CI).
    forced_demo = str(_get_secret("TRIPGENIE_DEMO_MODE", "false")).lower() == "true"
    demo_mode = forced_demo or not bool(api_key)

    return Settings(
        groq_api_key=api_key,
        anthropic_api_key=api_key,
        model_name=model_name,
        request_timeout_seconds=timeout_seconds,
        max_retries=max_retries,
        demo_mode=demo_mode,
    )


settings = load_settings()
