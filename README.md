# Shramii Voice AI Agent

A safety-first, text-simulated multi-agent workflow for confirming home-appliance repair visits. Built around explicit decision policies, traceable decisions, a grounded FAQ retriever, and collision-safe scheduling. No real calls are made.

## Quick start

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m app.main
pytest -q
```

See the project documentation and tests for agent behavior, database integration, and API design.
