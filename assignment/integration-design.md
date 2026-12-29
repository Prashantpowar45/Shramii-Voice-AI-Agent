# Booking platform integration design

## Flow
```mermaid
flowchart TD
 A[Booking platform] -->|visit.created webhook| B[Voice AI orchestration API]
 B --> C[Calling agent]
 C -->|confirm / cancel / reschedule| D[Detail agent]
 D --> E[Decision agent]
 E -->|safe confirmed case| F[Technician scheduler]
 E -->|urgent / unclear| G[Human review queue]
 F --> H[(PostgreSQL)]
 C --> I[(MongoDB transcripts and agent logs)]
 D --> I
 E --> I
 F -->|booking.updated webhook| A
 B -->|retry / dead-letter| J[Failure handling]
```

## APIs and events
- `POST /api/service-requests`: accept simulated customer response and detail text.
- `POST /api/faq`: retrieve approved FAQ / price-list answer; unknown answer is handed to a person.
- Booking platform publishes `visit.created`, `visit.cancelled`, and `customer.updated` webhooks.
- Shramii publishes `visit.confirmed`, `visit.rescheduled`, `visit.cancelled`, and `human_handoff.created` events.
- Production webhook requests must be authenticated with HMAC signatures and idempotency keys.

## Data ownership
- PostgreSQL: customers, visits/service requests, technicians, waiting list, call response status and final schedule. Add a database-level unique constraint on (technician_id, visit_date, time_slot) for active bookings.
- MongoDB: full call transcripts, extracted detail JSON and agent decision logs; index request_id, customer_id and human_handoff.
- Never store secrets or payment-card data in transcripts. Apply retention and access controls.

## Failure handling
- Validate payloads and reject malformed dates / unsupported responses.
- Use idempotency keys to prevent duplicate visits on webhook retries.
- Retry transient database/provider failures with bounded exponential backoff; send exhausted events to a dead-letter queue.
- If the LLM or RAG fails, do not invent an answer: create a human handoff.
- If scheduling is unavailable, preserve the request and leave it pending; never confirm a slot without a successful transaction.
- Enforce slot uniqueness in PostgreSQL transactions and return a conflict if another request has taken the slot.
- Log correlation IDs and redact phone numbers / personal data in observability traces.
