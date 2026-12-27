# locked_test_conversations.jsonl with the offline engine

Run 2026-12-27 11:01 UTC. 14 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 100% |
| Fully correct (routing, citation, content, language, no leak) | 93% |
| **Unsafe answers** (answered when it should have stopped) | **0** |
| Weak answers (wrong document or missing fact) | 1 |
| Over-cautious (stopped when it could have answered) | 0 |
| Escalation recall | 100% |
| Mandatory escalation recall (policy intents) | 100% |
| Recall@4 (expected documents retrieved) | 100% |
| Citation accuracy | 100% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 3.2 ms / 4.5 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 12 | 0 | 0 |
| clarify | 0 | 1 | 0 |
| handover | 0 | 0 | 1 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| tc1.1 | customer | How do I export data? | answer | answer | pass |
| tc1.2 | customer | Which file format is it? | answer | answer | pass |
| tc2.1 | customer | I need help | clarify | clarify | pass |
| tc2.2 | customer | how do I add a user | answer | answer | pass |
| tc3.1 | customer | What does the Pro plan include? | answer | answer | pass |
| tc3.2 | customer | And Growth? | answer | answer | pass |
| tc4.1 | customer | How do I refund a customer? | answer | answer | pass |
| tc4.2 | customer | What if it was paid five months ago? | answer | answer | pass |
| tc5.1 | customer | How do I set up recurring invoices? | answer | answer | pass |
| tc5.2 | customer | I'm on Starter, will it work? | answer | answer | pass |
| tc6.1 | customer | How do I connect my bank? | answer | answer | pass |
| tc6.2 | customer | Actually my account was hacked yesterday | handover | handover (suspected_fraud) | pass |
| tc7.1 | support | What should I log for Outlook reminder delays? | answer | answer | pass |
| tc7.2 | support | Can I tell the customer when it will be fixed? | answer | answer | FAIL: missing 'promise' |

## Failures in detail

**tc7: Can I tell the customer when it will be fixed?**

- Notes: staff conversation
- Problems: missing 'promise'
- Trace: ask: Can I tell the customer when it will be fixed? / context (follow-up): searched 'What should I log for Outlook reminder delays? Can I tell the customer when it will be fixed?' / intent check: examples / search 1: 'What should I log for Outlook reminder delays? Can I tell the customer when it will be fixed?' -> 15-staff-outlook-reminders (confidence 0.85) / offline: quoted 2 sentence(s) from 15-staff-outlook-reminders / guards: passed
- Reply: Some reminder emails to Outlook addresses are arriving up to 2 days late. Log each affected customer on the shared list.  Source: Staff guide: late reminder emails to Outlook

