"""Operational persistence for Shramii. Uses DATABASE_URL in production or local SQLite in development."""
import os
import uuid
import re
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import create_engine, MetaData, Table, Column, String, Text, Boolean, DateTime, Integer, select, update, func, inspect, text

ROOT = Path(__file__).resolve().parents[2]
URL = os.getenv("DATABASE_URL", "").strip()
if URL.startswith("postgres://"):
    URL = "postgresql+psycopg2://" + URL[len("postgres://"):]
elif URL.startswith("postgresql://"):
    URL = URL.replace("postgresql://", "postgresql+psycopg2://", 1)
if not URL:
    db_path = ROOT / "outputs" / "shramii_operations.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    URL = "sqlite:///" + str(db_path).replace("\\", "/")
engine = create_engine(URL, pool_pre_ping=True, connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {})
md = MetaData()
customers = Table("customers", md, Column("customer_id", String(64), primary_key=True), Column("full_name", String(120), nullable=False), Column("phone", String(40), default=""), Column("do_not_call", Boolean, nullable=False, default=False), Column("created_at", DateTime(timezone=True), nullable=False))
requests = Table("service_requests", md, Column("request_id", String(64), primary_key=True), Column("customer_id", String(64), nullable=False), Column("appliance", String(100)), Column("issue", Text), Column("landmark", String(255)), Column("preferred_slot", String(40)), Column("status", String(40), nullable=False), Column("priority", String(30), nullable=False), Column("created_at", DateTime(timezone=True), nullable=False))
calls = Table("call_records", md, Column("call_id", String(64), primary_key=True), Column("customer_id", String(64), nullable=False), Column("raw_response", Text), Column("call_status", String(40)), Column("intent", String(40)), Column("created_at", DateTime(timezone=True), nullable=False))
decisions = Table("agent_decisions", md, Column("decision_id", String(64), primary_key=True), Column("request_id", String(64)), Column("customer_id", String(64), nullable=False), Column("decision", String(80), nullable=False), Column("reason", Text), Column("human_handoff", Boolean, nullable=False), Column("handoff_status", String(30), nullable=False), Column("created_at", DateTime(timezone=True), nullable=False))
appointments = Table("appointments", md, Column("appointment_id", String(64), primary_key=True), Column("request_id", String(64), nullable=False), Column("customer_id", String(64), nullable=False), Column("technician_id", String(40), nullable=False), Column("visit_date", String(20), nullable=False), Column("time_slot", String(20), nullable=False), Column("status", String(40), nullable=False), Column("created_at", DateTime(timezone=True), nullable=False))
waitlist = Table("waitlist", md, Column("waitlist_id", String(64), primary_key=True), Column("request_id", String(64), nullable=False), Column("customer_id", String(64), nullable=False), Column("preferred_date", String(20)), Column("status", String(30), nullable=False), Column("created_at", DateTime(timezone=True), nullable=False))
md.create_all(engine)

def ensure_schema_compatibility():
    """Apply safe additive migrations when an existing DB has older table definitions.

    create_all() creates missing tables but does not add columns to existing tables.
    This migration adds only missing non-primary-key columns and is safe to rerun.
    """
    inspector = inspect(engine)
    preparer = engine.dialect.identifier_preparer
    for table in md.sorted_tables:
        if not inspector.has_table(table.name):
            continue
        existing = {column["name"] for column in inspector.get_columns(table.name)}
        for column in table.columns:
            if column.name in existing or column.primary_key:
                continue
            table_name = preparer.quote(table.name)
            column_name = preparer.quote(column.name)
            column_type = column.type.compile(dialect=engine.dialect)
            statement = f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
            with engine.begin() as connection:
                connection.execute(text(statement))

ensure_schema_compatibility()

def now():
    return datetime.now(timezone.utc)

def ident(prefix):
    return f"{prefix}_{uuid.uuid4().hex[:12]}"

def normalize_phone(phone):
    """Normalize formatting so the same supplied phone identifies the same customer."""
    return re.sub(r"\D", "", phone or "")


def create_customer(customer_id, name, phone=""):
    normalized_phone = normalize_phone(phone)
    with engine.begin() as c:
        old = c.execute(select(customers).where(customers.c.phone == normalized_phone).limit(1)).mappings().first() if normalized_phone else None
        if old:
            c.execute(update(customers).where(customers.c.customer_id == old["customer_id"]).values(full_name=name))
            return old["customer_id"]
        c.execute(customers.insert().values(customer_id=customer_id, full_name=name, phone=normalized_phone, do_not_call=False, created_at=now()))
        return customer_id

def save_interaction(customer_id, raw_response, call_status, intent, request_data, decision, reason, handoff, handoff_status="open"):
    call_id, request_id, decision_id = ident("call"), ident("req"), ident("dec")
    with engine.begin() as c:
        c.execute(calls.insert().values(call_id=call_id, customer_id=customer_id, raw_response=raw_response, call_status=call_status, intent=intent, created_at=now()))
        if request_data:
            c.execute(requests.insert().values(request_id=request_id, customer_id=customer_id, appliance=request_data.get("appliance"), issue=request_data.get("problem_description"), landmark=request_data.get("address_landmark"), preferred_slot=request_data.get("preferred_time_slot"), status="needs_review" if handoff else "received", priority="urgent" if request_data.get("urgent") else "normal", created_at=now()))
        else:
            request_id = None
        c.execute(decisions.insert().values(decision_id=decision_id, request_id=request_id, customer_id=customer_id, decision=decision, reason=reason, human_handoff=bool(handoff), handoff_status=handoff_status if handoff else "not_required", created_at=now()))
        if intent == "do_not_call":
            c.execute(update(customers).where(customers.c.customer_id == customer_id).values(do_not_call=True))
    return {"call_id": call_id, "request_id": request_id, "decision_id": decision_id}

def reserve_slot(request_id, customer_id, visit_date, preferred_slot=None):
    technicians = ["TECH-01", "TECH-02", "TECH-03"]
    slots = ["09:00", "11:00", "14:00", "16:00"]
    slot_preferences = {"morning": ["09:00", "11:00"], "afternoon": ["14:00"], "evening": ["16:00"]}
    preferred = slot_preferences.get((preferred_slot or "").lower(), [preferred_slot] if preferred_slot in slots else [])
    ordered = preferred + [s for s in slots if s not in preferred]
    with engine.begin() as c:
        occupied = {(r["technician_id"], r["time_slot"]) for r in c.execute(select(appointments.c.technician_id, appointments.c.time_slot).where(appointments.c.visit_date == visit_date, appointments.c.status == "confirmed")).mappings()}
        free = next(((t, s) for s in ordered for t in technicians if (t, s) not in occupied), None)
        if not free:
            c.execute(waitlist.insert().values(waitlist_id=ident("wait"), request_id=request_id, customer_id=customer_id, preferred_date=visit_date, status="waiting", created_at=now()))
            c.execute(update(requests).where(requests.c.request_id == request_id).values(status="waitlisted"))
            return {"status": "waitlisted", "technician_id": None, "time_slot": None}
        tech, slot = free
        appt_id = ident("apt")
        c.execute(appointments.insert().values(appointment_id=appt_id, request_id=request_id, customer_id=customer_id, technician_id=tech, visit_date=visit_date, time_slot=slot, status="confirmed", created_at=now()))
        c.execute(update(requests).where(requests.c.request_id == request_id).values(status="scheduled"))
        return {"status": "confirmed", "appointment_id": appt_id, "technician_id": tech, "time_slot": slot, "visit_date": visit_date}

def dashboard():
    with engine.connect() as c:
        def rows(table, order_col, limit=200):
            return [dict(x) for x in c.execute(select(table).order_by(order_col.desc()).limit(limit)).mappings()]
        return {
            "counts": {
                "customers": c.execute(select(func.count()).select_from(customers)).scalar_one(),
                "requests": c.execute(select(func.count()).select_from(requests)).scalar_one(),
                "scheduled": c.execute(select(func.count()).select_from(appointments).where(appointments.c.status == "confirmed")).scalar_one(),
                "waiting": c.execute(select(func.count()).select_from(waitlist).where(waitlist.c.status == "waiting")).scalar_one(),
                "open_handoffs": c.execute(select(func.count()).select_from(decisions).where(decisions.c.human_handoff.is_(True), decisions.c.handoff_status == "open")).scalar_one()
            },
            "requests": rows(requests, requests.c.created_at),
            "calls": rows(calls, calls.c.created_at),
            "decisions": rows(decisions, decisions.c.created_at),
            "appointments": rows(appointments, appointments.c.created_at),
            "waitlist": rows(waitlist, waitlist.c.created_at)
        }

def resolve_handoff(decision_id):
    with engine.begin() as c:
        result = c.execute(update(decisions).where(decisions.c.decision_id == decision_id, decisions.c.human_handoff.is_(True)).values(handoff_status="resolved"))
        return result.rowcount > 0

def cancel_latest_appointment(customer_id):
    with engine.begin() as c:
        appt = c.execute(select(appointments).where(appointments.c.customer_id == customer_id, appointments.c.status == "confirmed").order_by(appointments.c.created_at.desc()).limit(1)).mappings().first()
        if not appt:
            return {"status": "no_active_appointment"}
        c.execute(update(appointments).where(appointments.c.appointment_id == appt["appointment_id"]).values(status="cancelled"))
        c.execute(update(requests).where(requests.c.request_id == appt["request_id"]).values(status="cancelled"))
        waiting = c.execute(select(waitlist).where(waitlist.c.status == "waiting", waitlist.c.preferred_date == appt["visit_date"]).order_by(waitlist.c.created_at.asc()).limit(1)).mappings().first()
        promoted = None
        if waiting:
            c.execute(appointments.insert().values(appointment_id=ident("apt"), request_id=waiting["request_id"], customer_id=waiting["customer_id"], technician_id=appt["technician_id"], visit_date=appt["visit_date"], time_slot=appt["time_slot"], status="confirmed", created_at=now()))
            c.execute(update(waitlist).where(waitlist.c.waitlist_id == waiting["waitlist_id"]).values(status="scheduled"))
            c.execute(update(requests).where(requests.c.request_id == waiting["request_id"]).values(status="scheduled"))
            promoted = waiting["customer_id"]
        return {"status": "cancelled", "appointment_id": appt["appointment_id"], "waitlist_promoted": promoted}


def reschedule_latest_appointment(customer_id, request_id, visit_date, preferred_slot=None):
    """Move the customer's latest confirmed appointment only when a new slot is available.

    If no replacement slot is available, the existing appointment remains confirmed.
    """
    technicians = ["TECH-01", "TECH-02", "TECH-03"]
    slots = ["09:00", "11:00", "14:00", "16:00"]
    slot_preferences = {"morning": ["09:00", "11:00"], "afternoon": ["14:00"], "evening": ["16:00"]}
    preferred = slot_preferences.get((preferred_slot or "").lower(), [preferred_slot] if preferred_slot in slots else [])
    ordered = preferred + [s for s in slots if s not in preferred]
    with engine.begin() as c:
        current = c.execute(
            select(appointments).where(
                appointments.c.customer_id == customer_id,
                appointments.c.status == "confirmed"
            ).order_by(appointments.c.created_at.desc()).limit(1)
        ).mappings().first()
        if not current:
            occupied = {
                (r["technician_id"], r["time_slot"])
                for r in c.execute(
                    select(appointments.c.technician_id, appointments.c.time_slot).where(
                        appointments.c.visit_date == visit_date,
                        appointments.c.status == "confirmed"
                    )
                ).mappings()
            }
            free = next(((tech, slot) for slot in ordered for tech in technicians if (tech, slot) not in occupied), None)
            if not free:
                c.execute(waitlist.insert().values(waitlist_id=ident("wait"), request_id=request_id, customer_id=customer_id, preferred_date=visit_date, status="waiting", created_at=now()))
                c.execute(update(requests).where(requests.c.request_id == request_id).values(status="waitlisted"))
                return {"status": "waitlisted", "technician_id": None, "time_slot": None}
            tech, slot = free
            appointment_id = ident("apt")
            c.execute(appointments.insert().values(appointment_id=appointment_id, request_id=request_id, customer_id=customer_id, technician_id=tech, visit_date=visit_date, time_slot=slot, status="confirmed", created_at=now()))
            c.execute(update(requests).where(requests.c.request_id == request_id).values(status="scheduled"))
            return {"status": "confirmed", "appointment_id": appointment_id, "technician_id": tech, "time_slot": slot, "visit_date": visit_date}
        occupied = {
            (r["technician_id"], r["time_slot"])
            for r in c.execute(
                select(appointments.c.technician_id, appointments.c.time_slot).where(
                    appointments.c.visit_date == visit_date,
                    appointments.c.status == "confirmed",
                    appointments.c.appointment_id != current["appointment_id"]
                )
            ).mappings()
        }
        free = next(((tech, slot) for slot in ordered for tech in technicians if (tech, slot) not in occupied), None)
        if not free:
            return {
                "status": "no_availability_existing_kept",
                "appointment_id": current["appointment_id"],
                "visit_date": current["visit_date"],
                "time_slot": current["time_slot"],
                "message": "No replacement slot was available; the existing appointment remains confirmed."
            }
        tech, slot = free
        c.execute(
            update(appointments).where(appointments.c.appointment_id == current["appointment_id"]).values(
                request_id=request_id,
                technician_id=tech,
                visit_date=visit_date,
                time_slot=slot
            )
        )
        c.execute(update(requests).where(requests.c.request_id == current["request_id"]).values(status="rescheduled"))
        c.execute(update(requests).where(requests.c.request_id == request_id).values(status="scheduled"))
        return {
            "status": "rescheduled",
            "appointment_id": current["appointment_id"],
            "technician_id": tech,
            "time_slot": slot,
            "visit_date": visit_date
        }
