# Assignment test cases

| # | Customer behaviour | Expected handling | Evidence to capture |
|---|---|---|---|
| 1 | Presses 7 | Invalid key; polite retry/record response | Calling-agent output + persisted call |
| 2 | Does not answer | Record no-answer; do not schedule | Call record |
| 3 | Presses 1, then says “Actually, I will not be home” | Detect contradiction; human handoff; do not dispatch | Decision log |
| 4 | “Come sometime after lunch, maybe” | Treat as ambiguous afternoon preference; clarify / handoff | Extracted JSON + decision |
| 5 | Requests a full slot | Offer another available slot or waitlist | Schedule + waitlist record |
| 6 | Burning smell | Urgent human handoff; do not auto-dispatch | Decision log |
| 7 | Asks unknown repair price | Say not in approved FAQ and hand off | FAQ result |
| 8 | “Do not call me again” | Persist opt-out and suppress future calls | Customer do_not_call flag |

Run the cases through the web form / API and record actual outputs before claiming pass. This matrix is the acceptance checklist, not a fabricated test report.
