"""Audit-store factory: live MongoDB when configured, local JSONL fallback otherwise."""
import json
from pathlib import Path
from app.database.mongo_store import MongoAuditStore
class AuditStore:
    def __init__(self, path="outputs/audit_log.jsonl", mongo_uri: str | None = None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.mongo = None
        uri = mongo_uri
        if uri is None:
            import os
            uri = os.getenv("MONGODB_URI", "").strip()
        if uri:
            self.mongo = MongoAuditStore(uri)
            self.mongo.healthcheck()
    def append(self, collection: str, document: dict):
        if self.mongo: return self.mongo.append(collection, document)
        row = {"collection": collection, **document}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        return "local-jsonl"
    def close(self):
        if self.mongo: self.mongo.close()
