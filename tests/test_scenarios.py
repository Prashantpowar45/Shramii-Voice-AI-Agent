import pytest
from app.agents.calling_agent import CallingAgent
from app.agents.detail_agent import DetailAgent
from app.agents.decision_agent import DecisionAgent
from app.rag.knowledge_base import FAQRetriever
from app.services.scheduler import Scheduler
from app.graph.workflow import run_workflow

def test_invalid_key_7_is_logged():
    x=CallingAgent().process_response("C1","7"); assert x["call_status"]=="invalid_key" and x["raw_response"]=="7"
def test_no_answer_is_logged():
    assert CallingAgent().process_response("C1","no answer")["call_status"]=="no_answer"
def test_customer_changes_mind_after_confirm():
    s=run_workflow({"customer_id":"C1","response":"1","detail_text":"Actually, I will not be home tomorrow"}); assert s["decision"]=="clarification_or_handoff" and s["human_handoff"]
def test_vague_after_lunch_is_not_booked():
    d=DetailAgent().extract("Come sometime after lunch, maybe"); assert d["ambiguous"]
def test_waitlist_fills_freed_capacity_without_duplicate():
    visits=[{"customer_id":"C1","technician_id":"TECH-01","time":"09:00","status":"confirmed"}]; wait=[{"customer_id":"W1"},{"customer_id":"W2"}]
    out=Scheduler().build_schedule(visits,wait); keys=[(x["technician_id"],x["time"]) for x in out["schedule"]]; assert len(keys)==len(set(keys)) and len(out["waitlist_assigned"])==2
def test_burning_smell_escalates():
    d=DetailAgent().extract("There is a burning smell from my fridge"); r=DecisionAgent().decide("confirm",d); assert r["human_handoff"] and r["decision"]=="urgent_human_handoff"
def test_unknown_price_goes_to_human():
    x=FAQRetriever().answer("How much will the compressor replacement cost?"); assert not x["found"]
def test_do_not_call_opt_out():
    x=CallingAgent().process_response("C1","Do not call me again"); assert x["opt_out"] and x["intent"]=="do_not_call"
