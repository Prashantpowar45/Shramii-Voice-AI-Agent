# Shramii — Appliance Service Operations Platform

A safety-first, text-simulated customer service workflow for home-appliance repair coordination. The web application includes multi-agent request processing, persistent operational records, technician slot allocation, a grounded FAQ assistant. **No real phone calls are made**; telephony is intentionally outside this release.

## Features

- Customer service request form with simulated confirm, cancel, reschedule, no-answer and opt-out responses.
- Calling, detail-extraction and decision agents with explicit human-handoff decisions for urgent or ambiguous cases.
- Persistent customer, call, service-request, decision, appointment and waitlist records.
- Collision-aware technician scheduling across three demo technicians and four daily time slots. Morning/afternoon/evening preferences are mapped to available concrete slots.
- Approved FAQ lookup. Questions not covered by the knowledge base are explicitly marked for human follow-up; answers are not invented.
- Protected admin API for operations dashboard data and human-handoff resolution (no admin UI in the current frontend).
- Health endpoint and automated pytest suite.

## Local setup (Windows PowerShell)

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `ADMIN_API_KEY` in `.env` before using the admin console. For local development, the operational store creates `outputs/shramii_operations.db` (SQLite) automatically when `DATABASE_URL` is not set.

Start the API:

```powershell
uvicorn app.api:app --reload
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal. Configure the Vite dev server proxy for `/api` to `http://127.0.0.1:8000` if it is not already present in `vite.config.js`.

Run tests:

```powershell
python -m pytest -q
```

## API

- `GET /api/health` — service health.
- `POST /api/service-requests` — create a customer, execute the agent workflow and persist its results; confirmed and sufficiently complete requests attempt slot allocation.
- `POST /api/faq` — query the approved FAQ knowledge base.
- `GET /api/admin/dashboard` — operational summary; requires `X-Admin-Key` header.
- `PATCH /api/admin/handoffs/resolve` — resolve an open handoff; requires `X-Admin-Key` header.

Interactive API documentation is available at `/docs`.

## Deployment (Render)

The included `render.yaml` configures the web service. In Render, set:
- `ADMIN_API_KEY`: a long, unique secret.
- `DATABASE_URL`: a managed PostgreSQL connection string (use the provider's internal URL when the database and web service share the same region).
- `MONGODB_URI`: MongoDB connection string for optional agent-interaction audit documents. If omitted, MongoDB audit writes are skipped and PostgreSQL remains the operational source of truth.
- `CORS_ORIGINS`: the exact allowed frontend origin(s), comma-separated.

SQLite is suitable for local development, not durable production storage on an ephemeral filesystem. Use managed PostgreSQL for deployed data. After setting environment variables, redeploy and verify `/api/health`, `/docs`, customer submission and the authenticated admin dashboard.

## Scope and operational limitations

This release simulates call outcomes through a web form. It does not dial customers, receive telephone calls, send SMS, or connect to a live call provider. The technician roster and service slots are sample operational configuration; replace them with the business's real technicians, skills, service areas and availability before live use. The FAQ is a small approved text knowledge base, not a vector-database semantic RAG system. Admin authentication uses a shared API key; add user accounts, role-based access, rate limiting and audit controls before public commercial deployment.

MongoDB audit persistence is optional and activates when `MONGODB_URI` is configured. LangSmith tracing is optional and activates only when `LANGSMITH_TRACING=true`, its SDK and `LANGSMITH_API_KEY` are configured. Use mock or consented data only; traces may contain customer text.
