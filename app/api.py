"""Production-oriented API for customer service requests, agent decisions and operations."""
import os
import uuid
import secrets
import logging
from datetime import date, timedelta
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import text
from app.graph.workflow import run_workflow
from app.rag.knowledge_base import FAQRetriever
from app.services.operations_store import engine, create_customer, save_interaction, reserve_slot, dashboard, resolve_handoff, cancel_latest_appointment, reschedule_latest_appointment
from app.services.mongo_store import save_agent_interaction

logger = logging.getLogger("shramii.api")

app = FastAPI(title="Shramii Service Operations", version="2.0.0", description="Appliance service request coordination platform")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "*").split(","), allow_methods=["GET", "POST", "PATCH"], allow_headers=["Content-Type", "X-Admin-Key"])

class ServiceRequest(BaseModel):
    customer_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(default="", max_length=40)
    response: str = Field(default="1", max_length=100)
    detail_text: str = Field(min_length=3, max_length=1000)
    visit_date: str | None = None

class FAQRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)

class HandoffUpdate(BaseModel):
    decision_id: str

def require_admin(key: str | None):
    expected = os.getenv("ADMIN_API_KEY", "").strip()
    if not expected:
        raise HTTPException(status_code=503, detail="Admin API is disabled until ADMIN_API_KEY is configured.")
    if not secrets.compare_digest(key or "", expected):
        raise HTTPException(status_code=401, detail="Invalid admin credentials.")

@app.get("/api/health")
def health():
    storage = "postgresql" if os.getenv("DATABASE_URL") else "sqlite"
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Database unavailable ({storage}).") from exc
    return {"status": "ok", "service": "Shramii Service Operations", "storage": storage, "database": "connected"}

@app.post("/api/service-requests")
def submit_service_request(payload: ServiceRequest):
    customer_id = "CUS-" + uuid.uuid4().hex[:10].upper()
    try:
        customer_id = create_customer(customer_id, payload.customer_name, payload.phone)
        state = run_workflow({"customer_id": customer_id, "customer_name": payload.customer_name, "response": payload.response, "detail_text": payload.detail_text})
        extracted = state.get("extracted_details") or {}
        decision = state.get("decision", "manual_review")
        handoff = bool(state.get("human_handoff"))
        should_schedule = (decision == "visit_confirmed_pending_details" or state.get("intent") == "reschedule") and not handoff
        requested_day = None
        if should_schedule:
            try:
                requested_day = date.fromisoformat(payload.visit_date) if payload.visit_date else date.today() + timedelta(days=1)
            except ValueError:
                raise HTTPException(status_code=422, detail="visit_date must use YYYY-MM-DD.")
            if requested_day < date.today():
                raise HTTPException(status_code=422, detail="visit_date cannot be in the past.")
        saved = save_interaction(customer_id, state.get("raw_response", payload.response), state.get("call_status", "unknown"), state.get("intent", "unknown"), extracted, decision, state.get("decision_reason", ""), handoff)
        mongo_audit = save_agent_interaction(request_id=saved.get("request_id"), customer_id=customer_id, raw_response=state.get("raw_response", payload.response), intent=state.get("intent", "unknown"), extracted_details=extracted, decision=decision, reason=state.get("decision_reason", ""), human_handoff=handoff)
        booking = cancel_latest_appointment(customer_id) if state.get("intent") == "cancel" else None
        if should_schedule and saved["request_id"]:
            if state.get("intent") == "reschedule":
                booking = reschedule_latest_appointment(customer_id, saved["request_id"], requested_day.isoformat(), extracted.get("preferred_time_slot"))
            else:
                booking = reserve_slot(saved["request_id"], customer_id, requested_day.isoformat(), extracted.get("preferred_time_slot"))
        message = "Request received and processed."
        if booking and booking.get("status") == "no_active_appointment":
            message = "No active appointment was found for this customer, so no slot was cancelled."
        elif booking and booking.get("status") == "cancelled":
            message = "Appointment cancelled." + (" The next eligible waitlisted customer was promoted." if booking.get("waitlist_promoted") else " The released slot is now available.")
        return {"customer_id": customer_id, "workflow": state, "records": saved, "mongo_audit": mongo_audit, "booking": booking, "message": message}
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Service request processing failed")
        safe_detail = str(getattr(exc, "orig", exc))[:500]
        raise HTTPException(status_code=500, detail=f"Unable to process service request: {type(exc).__name__}: {safe_detail}") from exc

@app.post("/api/faq")
def ask_faq(payload: FAQRequest):
    try:
        result = FAQRetriever().answer(payload.question)
        return {**result, "human_handoff_required": not result.get("found", False)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail="FAQ service is temporarily unavailable.") from exc

@app.get("/api/admin/dashboard")
def admin_dashboard(x_admin_key: str | None = Header(default=None)):
    require_admin(x_admin_key)
    try:
        return dashboard()
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to load operations dashboard.") from exc

@app.patch("/api/admin/handoffs/resolve")
def close_handoff(payload: HandoffUpdate, x_admin_key: str | None = Header(default=None)):
    require_admin(x_admin_key)
    if not resolve_handoff(payload.decision_id):
        raise HTTPException(status_code=404, detail="Open handoff not found.")
    return {"status": "resolved", "decision_id": payload.decision_id}

frontend_dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
