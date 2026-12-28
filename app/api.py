"""HTTP API and web entry point for the Shramii demo."""
from pathlib import Path
from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app.graph.workflow import run_workflow

app = FastAPI(title="Shramii Voice AI Agent", version="1.0.0", description="Appliance-service coordination demo")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class DemoRequest(BaseModel):
    customer_name: str = Field(default="Demo Customer", max_length=100)
    customer_id: str = Field(default="CUST-DEMO", max_length=50)
    response: str = Field(default="1", max_length=100)
    detail_text: str = Field(default="Washing machine making noise near City Mall", max_length=500)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Shramii Voice AI Agent"}

@app.post("/api/demo")
def demo(payload: DemoRequest):
    result = run_workflow({
        "customer_id": payload.customer_id,
        "customer_name": payload.customer_name,
        "response": payload.response,
        "detail_text": payload.detail_text,
    })
    return {"customer": payload.customer_name, "workflow": result}

frontend_dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
