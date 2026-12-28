
"""LangSmith tracing and observability helpers."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from project root
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=False)

# Import LangSmith tracing decorator
try:
    from langsmith import traceable
except ImportError:
    traceable = None


def traced(name: str):
    """Apply LangSmith tracing to a function when available."""

    def decorate(fn):
        if traceable is None:
            return fn

        return traceable(
            name=name,
            run_type="chain"
        )(fn)

    return decorate


def langsmith_status() -> dict:
    """Return LangSmith configuration status."""

    tracing_value = (
        os.getenv("LANGSMITH_TRACING")
        or os.getenv("LANGCHAIN_TRACING_V2", "false")
    ).strip().lower()

    api_key = (
        os.getenv("LANGSMITH_API_KEY")
        or os.getenv("LANGCHAIN_API_KEY", "")
    ).strip()

    project = (
        os.getenv("LANGSMITH_PROJECT")
        or os.getenv("LANGCHAIN_PROJECT", "default")
    ).strip()

    enabled = tracing_value in ("true", "1", "yes")
    configured = bool(api_key)

    return {
        "enabled": enabled and configured,
        "tracing_requested": enabled,
        "configured": configured,
        "project": project or "default",
        "sdk_installed": traceable is not None,
        "note": (
            "Use mock or consented data only; "
            "traces may contain customer text."
        )
    }
