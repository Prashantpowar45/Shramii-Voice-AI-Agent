from app.agents.calling_agent import CallingAgent
from app.agents.detail_agent import DetailAgent
from app.agents.decision_agent import DecisionAgent
from app.rag.knowledge_base import FAQRetriever
from app.graph.workflow import run_workflow


def test_calling_agent_maps_confirmation_and_opt_out():
    agent = CallingAgent()
    assert agent.process_response("C1", "1")["intent"] == "confirm"
    opt_out = agent.process_response("C1", "Do not call me again")
    assert opt_out["intent"] == "do_not_call"
    assert opt_out["opt_out"] is True


def test_detail_agent_extracts_slot_and_urgent_signal():
    agent = DetailAgent()
    details = agent.extract("Washing machine making noise near City Mall morning")
    assert details["appliance"] == "washing machine"
    assert details["preferred_time_slot"] == "morning"
    assert "address_landmark" not in details["missing_fields"]
    urgent = agent.extract("Smoke from microwave near City Mall morning")
    assert urgent["urgent"] is True


def test_decision_agent_holds_ambiguous_request_for_human():
    decision = DecisionAgent().decide("confirm", {"ambiguous": True, "missing_fields": ["preferred_time_slot"]})
    assert decision["human_handoff"] is True
    assert decision["decision"] == "clarification_or_handoff"


def test_faq_returns_only_approved_answers_and_flags_unknown():
    faq = FAQRetriever()
    known = faq.answer("What are your service hours?")
    unknown = faq.answer("Can you repair an industrial boiler?")
    assert known["found"] is True
    assert known["source"]
    assert unknown["found"] is False


def test_workflow_runs_and_routes_confirmed_details():
    state = run_workflow({
        "customer_id": "TEST-CUSTOMER",
        "response": "1",
        "detail_text": "Washing machine making noise near City Mall morning",
    })
    assert state["intent"] == "confirm"
    assert state["decision"] == "visit_confirmed_pending_details"
    assert state["human_handoff"] is False


def test_workflow_routes_opt_out_without_detail_extraction():
    state = run_workflow({
        "customer_id": "TEST-CUSTOMER",
        "response": "Do not call me again",
        "detail_text": "",
    })
    assert state["intent"] == "do_not_call"
    assert state["decision"] == "suppress_future_calls"
