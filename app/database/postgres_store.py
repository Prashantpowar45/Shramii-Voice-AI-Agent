"""Live PostgreSQL persistence using SQLAlchemy. Configure DATABASE_URL to enable."""
from __future__ import annotations
import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
class PostgresStore:
    def __init__(self, database_url: str | None = None):
        self.database_url = database_url or os.getenv("DATABASE_URL", "").strip()
        if not self.database_url: raise RuntimeError("DATABASE_URL is not configured")
        if self.database_url.startswith("postgres://"):
            self.database_url = "postgresql+psycopg2://" + self.database_url[len("postgres://"):]
        elif self.database_url.startswith("postgresql://"):
            self.database_url = self.database_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        self.engine: Engine = create_engine(self.database_url, pool_pre_ping=True, pool_recycle=300)
    def healthcheck(self) -> bool:
        with self.engine.connect() as conn:
            return conn.execute(text("SELECT 1")).scalar_one() == 1
    def initialize_schema(self) -> None:
        schema_path = Path(__file__).with_name("schema.sql")
        statements = [s.strip() for s in schema_path.read_text(encoding="utf-8").split(";") if s.strip()]
        with self.engine.begin() as conn:
            for statement in statements:
                if statement.startswith("--"):
                    lines = statement.splitlines()
                    statement = "\n".join(line for line in lines if not line.lstrip().startswith("--")).strip()
                if statement.upper().startswith(("CREATE TABLE", "CREATE INDEX")):
                    conn.execute(text(statement))
    def record_call(self, call_id: str, customer_id: str, raw_response: str, call_status: str, intent: str) -> None:
        with self.engine.begin() as conn:
            conn.execute(text("""INSERT INTO customers(customer_id, full_name, phone)
                VALUES (:customer_id, :full_name, :phone) ON CONFLICT (customer_id) DO NOTHING"""),
                {"customer_id": customer_id, "full_name": customer_id, "phone": "MOCK-NOT-PROVIDED"})
            conn.execute(text("""INSERT INTO call_responses(call_id, customer_id, raw_response, call_status, intent)
                VALUES (:call_id, :customer_id, :raw_response, :call_status, :intent)
                ON CONFLICT (call_id) DO NOTHING"""),
                {"call_id": call_id, "customer_id": customer_id, "raw_response": raw_response, "call_status": call_status, "intent": intent})
    def record_decision(self, decision_id: str, customer_id: str, decision: str, reason: str, handoff: bool) -> None:
        query = text("""INSERT INTO agent_decisions(decision_id, customer_id, decision, reason, human_handoff)
            VALUES (:decision_id, :customer_id, :decision, :reason, :human_handoff)
            ON CONFLICT (decision_id) DO NOTHING""")
        with self.engine.begin() as conn:
            conn.execute(text("""INSERT INTO customers(customer_id, full_name, phone)
                VALUES (:customer_id, :full_name, :phone) ON CONFLICT (customer_id) DO NOTHING"""),
                {"customer_id": customer_id, "full_name": customer_id, "phone": "MOCK-NOT-PROVIDED"})
            conn.execute(query, {"decision_id": decision_id, "customer_id": customer_id, "decision": decision, "reason": reason, "human_handoff": handoff})
    def tomorrow_schedule(self) -> list[dict]:
        query = text("""SELECT t.technician_id, t.full_name AS technician, v.visit_date,
                             v.time_slot, c.full_name AS customer, v.status
                      FROM visits v JOIN technicians t USING (technician_id)
                      JOIN customers c USING (customer_id)
                      WHERE v.visit_date = CURRENT_DATE + INTERVAL '1 day'
                      ORDER BY t.technician_id, v.time_slot""")
        with self.engine.connect() as conn:
            return [dict(row) for row in conn.execute(query).mappings().all()]
    def close(self) -> None:
        self.engine.dispose()
