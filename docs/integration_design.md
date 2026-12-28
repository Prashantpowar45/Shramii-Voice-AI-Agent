# Existing booking platform integration design

## API surface
- `POST /v1/calls`: create an outbound call job with customer consent and booking reference.
- `POST /v1/webhooks/telephony`: receive provider events (`answered`, `no_answer`, DTMF, transcript, opt-out). Verify webhook signature and enforce idempotency using provider event ID.
- `GET /v1/visits/{visit_id}`: read current visit and slot.
- `PATCH /v1/visits/{visit_id}`: update status only after capacity validation.
- `POST /v1/handoffs`: create human-review task with transcript, extracted fields, urgency, and reason.

## Event flow
Booking platform emits `visit.reminder_due` → orchestration service queues call → telephony webhook stores raw event → Calling Agent classifies response → Detail Agent extracts fields → Decision Agent validates policy/capacity → PostgreSQL transaction writes visit/schedule → MongoDB stores transcript and agent trace.

## Data ownership
PostgreSQL is the source of truth for customers, technicians, visits, waitlist and schedule because joins, transactions and unique slot constraints matter. MongoDB stores variable-length transcripts, extracted JSON and decision/audit documents.

## Reliability and safety
- Use signed webhooks, retries with exponential backoff, idempotency keys, dead-letter queue and correlation IDs.
- Use a database transaction and `UNIQUE(technician_id, visit_date, time_slot)` to prevent double booking; on conflict, reload capacity and offer alternatives.
- Never auto-dispatch urgent burning/smoke reports; immediately hand off to a human safety queue.
- Persist opt-out and suppress all future outbound calls.
- If RAG has no approved evidence, do not invent a price or policy; say it is unknown and hand off.
- If MongoDB is unavailable, queue audit writes and retry; operational booking state remains in PostgreSQL. If PostgreSQL is unavailable, do not confirm or allocate a slot.
