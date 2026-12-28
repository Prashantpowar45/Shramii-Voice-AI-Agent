from datetime import datetime, timezone

class CallingAgent:
    """Interprets a simulated outbound-call result and always records it."""
    def process_response(self, customer_id: str, response: str) -> dict:
        raw = (response or "").strip()
        lower = raw.lower()
        if lower in {"no answer", "unanswered", "timeout", ""}:
            status, intent, opt_out = "no_answer", "unknown", False
        elif any(x in lower for x in ["do not call", "don't call", "stop calling", "call me again nako", "punha phone nako"]):
            status, intent, opt_out = "opt_out", "do_not_call", True
        elif raw == "1":
            status, intent, opt_out = "answered", "confirm", False
        elif raw == "2":
            status, intent, opt_out = "answered", "cancel", False
        elif raw == "3":
            status, intent, opt_out = "answered", "reschedule", False
        else:
            status, intent, opt_out = "invalid_key", "unknown", False
        return {"customer_id": customer_id, "raw_response": raw, "call_status": status, "intent": intent, "opt_out": opt_out, "recorded_at": datetime.now(timezone.utc).isoformat()}
