"""LangSmith tracing helpers. Tracing activates only with LANGSMITH_TRACING=true and an API key."""
import os
try:
    from langsmith import traceable
except ImportError:
    traceable = None
def traced(name: str):
    def decorate(fn):
        if traceable is None: return fn
        return traceable(name=name, run_type="chain")(fn)
    return decorate
def langsmith_status() -> dict:
    enabled = os.getenv("LANGSMITH_TRACING", "false").lower() == "true"
    configured = bool(os.getenv("LANGSMITH_API_KEY"))
    return {"enabled": enabled and configured, "project": os.getenv("LANGSMITH_PROJECT", "default"),
            "configured": configured, "note": "Trace inputs may contain customer text; use mock or consented data only."}
