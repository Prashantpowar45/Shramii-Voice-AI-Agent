from langgraph.graph import StateGraph, END
from app.graph.state import AgentState
from app.agents.calling_agent import CallingAgent
from app.agents.detail_agent import DetailAgent
from app.agents.decision_agent import DecisionAgent
from app.rag.knowledge_base import FAQRetriever
from app.observability import traced

calling=CallingAgent(); detail=DetailAgent(); decision=DecisionAgent(); rag=FAQRetriever()
def call_node(state: AgentState):
    result=calling.process_response(state.get("customer_id","CUST-UNKNOWN"),state.get("response",""))
    return {**result,"events":state.get("events",[])+[{"node":"calling_agent","result":result}]}
def route_after_call(state: AgentState):
    if state.get("opt_out"): return "decision"
    if state.get("call_status") != "answered": return "decision"
    if state.get("intent") in {"confirm","reschedule"}: return "detail"
    return "decision"
def detail_node(state: AgentState):
    extracted=detail.extract(state.get("detail_text",""))
    return {"extracted_details":extracted,"events":state.get("events",[])+[{"node":"detail_agent","result":extracted}]}
def rag_node(state: AgentState):
    result=rag.answer(state.get("rag_question",""))
    return {"rag_answer":result["answer"],"human_handoff":not result["found"],"handoff_reason":"FAQ answer not present in approved knowledge base." if not result["found"] else "","events":state.get("events",[])+[{"node":"rag","result":result}]}
def decision_node(state: AgentState):
    result=decision.decide(state.get("intent","unknown"),state.get("extracted_details",{}))
    return {"decision":result["decision"],"decision_reason":result["reason"],"human_handoff":result["human_handoff"],"handoff_reason":result["reason"] if result["human_handoff"] else "","events":state.get("events",[])+[{"node":"decision_agent","result":result}]}
def build_graph():
    graph=StateGraph(AgentState)
    graph.add_node("calling",call_node); graph.add_node("detail",detail_node); graph.add_node("decision",decision_node); graph.add_node("rag",rag_node)
    graph.set_entry_point("calling")
    graph.add_conditional_edges("calling",route_after_call,{"detail":"detail","decision":"decision"})
    graph.add_edge("detail","decision"); graph.add_edge("decision",END)
    return graph.compile()
workflow=build_graph()
@traced("shramii_voice_agent_workflow")
def run_workflow(payload: dict):
    """Execute the graph; LangSmith records this run when tracing is configured."""
    return workflow.invoke(payload)
