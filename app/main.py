import argparse
import json
import uuid
from pathlib import Path
from app.graph.workflow import run_workflow
from app.rag.knowledge_base import FAQRetriever
from app.database.audit_store import AuditStore
from app.database.postgres_store import PostgresStore
from app.services.scheduler import Scheduler
from app.observability import langsmith_status
from app.config import OPENAI_API_KEY  
ROOT = Path(__file__).resolve().parents[1]
def main():
    parser = argparse.ArgumentParser(description="Shramii Voice AI Agent - text simulation")
    parser.add_argument("--customer", default="CUST-001")
    parser.add_argument("--response", default="1")
    parser.add_argument("--details", default="Washing machine making noise, near City Mall, morning")
    parser.add_argument("--faq", default="How much is the inspection visit charge?")
    args = parser.parse_args()
    state = run_workflow({"customer_id": args.customer, "customer_name": "Demo Customer", "response": args.response, "detail_text": args.details})
    faq = FAQRetriever().answer(args.faq)
    call_id, decision_id = str(uuid.uuid4()), str(uuid.uuid4())
    audit = AuditStore()
    audit.append("call_transcripts", {"call_id": call_id, "customer_id": args.customer, "response": args.response, "call_status": state.get("call_status")})
    audit.append("extracted_details", {"call_id": call_id, "customer_id": args.customer, "details": state.get("extracted_details", {})})
    audit.append("agent_decisions", {"decision_id": decision_id, "call_id": call_id, "customer_id": args.customer, "decision": state.get("decision"), "reason": state.get("decision_reason"), "human_handoff": state.get("human_handoff", False)})
    database_status = "not_configured"
    postgres = None
    try:
        import os
        if os.getenv("DATABASE_URL", "").strip():
            postgres = PostgresStore()
            postgres.initialize_schema()
            postgres.record_call(call_id, args.customer, args.response, state.get("call_status", "unknown"), state.get("intent", "unknown"))
            postgres.record_decision(decision_id, args.customer, state.get("decision", "unknown"), state.get("decision_reason", ""), state.get("human_handoff", False))
            database_status = "postgres_connected_and_records_saved"
    finally:
        if postgres: postgres.close()
        audit.close()
    demo_visits = json.loads((ROOT / "data/mock_visits.json").read_text(encoding="utf-8"))
    waiting = json.loads((ROOT / "data/waiting_list.json").read_text(encoding="utf-8"))
    schedule = Scheduler().build_schedule(demo_visits, waiting)
    print(json.dumps({"workflow": state, "faq": faq, "schedule": schedule, "database_status": database_status, "audit_store": "mongodb" if audit.mongo else "local-jsonl", "langsmith": langsmith_status()}, indent=2, ensure_ascii=False, default=str))
if __name__ == "__main__":
    main()
