"""Live MongoDB audit persistence using PyMongo. Configure MONGODB_URI to enable."""
from __future__ import annotations
import os
from datetime import datetime, timezone
from pymongo import MongoClient
class MongoAuditStore:
    COLLECTIONS = {"call_transcripts", "extracted_details", "agent_decisions"}
    def __init__(self, uri: str | None = None, database: str | None = None):
        self.uri = uri or os.getenv("MONGODB_URI", "").strip()
        if not self.uri: raise RuntimeError("MONGODB_URI is not configured")
        self.client = MongoClient(self.uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
        self.db = self.client[database or os.getenv("MONGODB_DATABASE", "shramii_voice_agent")]
    def healthcheck(self) -> bool:
        self.client.admin.command("ping")
        return True
    def append(self, collection: str, document: dict) -> str:
        if collection not in self.COLLECTIONS: raise ValueError(f"Unsupported audit collection: {collection}")
        payload = {**document, "created_at": datetime.now(timezone.utc)}
        result = self.db[collection].insert_one(payload)
        return str(result.inserted_id)
    def find_handoffs(self, limit: int = 50) -> list[dict]:
        docs = self.db.agent_decisions.find({"human_handoff": True}).sort("created_at", -1).limit(limit)
        return [{**doc, "_id": str(doc["_id"])} for doc in docs]
    def close(self) -> None:
        self.client.close()
