// MongoDB collections: call_transcripts, extracted_details, agent_decisions
// Example saved call_transcripts document:
// { call_id: "CALL-001", customer_id: "CUST-001", transcript: "Press 1...", language: "en", created_at: ISODate() }
// Find all cases escalated to a human:
db.agent_decisions.find({ human_handoff: true }, { customer_id: 1, decision: 1, reason: 1, _id: 0 });
