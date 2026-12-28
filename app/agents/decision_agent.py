from app.services.scheduler import Scheduler
class DecisionAgent:
    def __init__(self): self.scheduler=Scheduler()
    def decide(self, intent: str, details: dict | None = None) -> dict:
        details=details or {}
        if intent == "do_not_call": return {"decision":"suppress_future_calls", "reason":"Customer explicitly opted out of further calls.", "human_handoff":False}
        if details.get("urgent"): return {"decision":"urgent_human_handoff", "reason":"Potential burning/smoke hazard requires immediate human safety triage.", "human_handoff":True}
        if details.get("ambiguous") or details.get("missing_fields"):
            return {"decision":"clarification_or_handoff", "reason":"Required visit details or a definite time slot are missing; do not create an unsafe booking.", "human_handoff":True}
        if intent == "cancel": return {"decision":"cancel_visit_and_offer_waitlist", "reason":"Customer cancelled; release the slot and offer it to the next eligible waiting customer.", "human_handoff":False}
        if intent == "reschedule": return {"decision":"reschedule_pending", "reason":"Customer requested a new slot; check capacity before changing the existing booking.", "human_handoff":False}
        if intent == "confirm": return {"decision":"visit_confirmed_pending_details", "reason":"Customer confirmed the visit; validate visit details before final dispatch.", "human_handoff":False}
        return {"decision":"manual_review", "reason":"Response could not be classified confidently.", "human_handoff":True}
