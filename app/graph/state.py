from typing import TypedDict, Any
class AgentState(TypedDict, total=False):
    customer_id: str
    customer_name: str
    response: str
    call_status: str
    intent: str
    opt_out: bool
    detail_text: str
    extracted_details: dict[str, Any]
    rag_question: str
    rag_answer: str
    decision: str
    decision_reason: str
    human_handoff: bool
    handoff_reason: str
    events: list[dict[str, Any]]
