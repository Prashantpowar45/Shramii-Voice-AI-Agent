"""Optional MongoDB audit persistence for agent interaction documents."""
import os
from datetime import datetime, timezone

_client = None
_collection = None

def get_collection():
    global _client, _collection
    uri = os.getenv("MONGODB_URI", "").strip()
    if not uri:
        return None
    if _collection is None:
        from pymongo import MongoClient
        _client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        _client.admin.command("ping")
        database = _client[os.getenv("MONGODB_DATABASE", "shramii")]
        _collection = database[os.getenv("MONGODB_COLLECTION", "agent_interactions")]
        _collection.create_index("request_id")
        _collection.create_index("customer_id")
        _collection.create_index("human_handoff")
    return _collection

def save_agent_interaction(*, request_id, customer_id, raw_response, intent, extracted_details, decision, reason, human_handoff):
    collection = get_collection()
    if collection is None:
        return {"status": "skipped", "reason": "MONGODB_URI is not configured"}
    document = {
        "request_id": request_id, "customer_id": customer_id,
        "raw_response": raw_response, "intent": intent,
        "extracted_details": extracted_details or {}, "decision": decision,
        "reason": reason, "human_handoff": bool(human_handoff),
        "created_at": datetime.now(timezone.utc),
    }
    result = collection.insert_one(document)
    return {"status": "saved", "document_id": str(result.inserted_id)}
