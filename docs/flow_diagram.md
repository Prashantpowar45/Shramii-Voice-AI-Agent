# Agent flow
```mermaid
flowchart TD
 A[Outbound call simulation] --> B[Calling Agent: log every response]
 B --> C{Opt-out / no answer / invalid?}
 C -->|Yes| H[Decision + audit log]
 C -->|No: confirm or reschedule| D[Detail Agent: bilingual structured extraction]
 D --> E[Decision Agent: urgency + completeness + capacity]
 E --> F{Human needed?}
 F -->|Yes| G[Human handoff queue + reason]
 F -->|No| I[Schedule update / waitlist fill]
 J[FAQ question] --> K[RAG over approved FAQ + price list]
 K --> L{Evidence found?}
 L -->|No| G
 L -->|Yes| M[Grounded response]
```
