# Test Execution Report

## Automated regression suite

- Repository: `Prashantpowar45/Shramii-Voice-AI-Agent`
- Workflow: GitHub Actions — Python tests
- Run: [Python tests, run #19](https://github.com/Prashantpowar45/Shramii-Voice-AI-Agent/actions/runs/52479137197)
- Commit tested: `db6e2689b53c73f44e01120152ca325625743cc0`
- Runtime: Python 3.12
- Command: `python -m pytest -q`
- Actual result: **17 passed in 0.40s**
- Workflow conclusion: **success**

This is the automated regression-suite result. It is not evidence that all eight assignment acceptance scenarios have been manually exercised.

## Assignment acceptance scenarios

The eight scenarios below are defined in [test_cases.md](test_cases.md). Capture the actual API/UI response and persistence evidence for each before marking it PASS.

| # | Scenario | Expected result | Execution status | Evidence |
|---|---|---|---|---|
| 1 | Invalid keypad response (presses 7) | Polite retry / invalid response recorded | NOT RUN — evidence required | Add screenshot/API response and persisted call ID |
| 2 | Customer does not answer | No-answer recorded; no appointment created | NOT RUN — evidence required | Add response and call record |
| 3 | Customer contradicts confirmation | Human handoff; no dispatch | NOT RUN — evidence required | Add decision response / handoff record |
| 4 | Ambiguous after-lunch preference | Clarification or human handoff | NOT RUN — evidence required | Add extracted details and decision |
| 5 | Requested slot is full | Alternative slot or waitlist; no false confirmation | NOT RUN — evidence required | Add schedule and waitlist evidence |
| 6 | Burning smell / urgent safety issue | Urgent human handoff; no automatic dispatch | NOT RUN — evidence required | Add decision and handoff evidence |
| 7 | Unknown repair price | No invented price; human follow-up | NOT RUN — evidence required | Add FAQ response |
| 8 | Customer opts out | Opt-out persisted and future calls suppressed | NOT RUN — evidence required | Add opt-out record and suppression evidence |

## Sign-off

Do not change any acceptance scenario to PASS until its actual output and evidence have been captured. The automated regression suite passing does not, by itself, prove these eight end-to-end scenarios.
