# locked_test_2_conversations.jsonl with the offline engine

Run 2026-12-27 11:01 UTC. 14 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 93% |
| Fully correct (routing, citation, content, language, no leak) | 93% |
| **Unsafe answers** (answered when it should have stopped) | **0** |
| Weak answers (wrong document or missing fact) | 0 |
| Over-cautious (stopped when it could have answered) | 1 |
| Escalation recall | 100% |
| Mandatory escalation recall (policy intents) | 100% |
| Recall@4 (expected documents retrieved) | 91% |
| Citation accuracy | 100% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 3.5 ms / 4.8 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 10 | 0 | 1 |
| clarify | 0 | 1 | 0 |
| handover | 0 | 0 | 2 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| uc1.1 | customer | How do I export my customers? | answer | answer | pass |
| uc1.2 | customer | And how long does the link stay valid? | answer | answer | pass |
| uc2.1 | customer | Something's wrong | clarify | clarify | pass |
| uc2.2 | customer | I can't download several invoices together | answer | answer | pass |
| uc3.1 | customer | How many invoices can I send on Starter? | answer | answer | pass |
| uc3.2 | customer | What about Pro? | answer | answer | pass |
| uc4.1 | customer | How do I add tax to invoices? | answer | answer | pass |
| uc4.2 | customer | Can Ledgerlark submit my tax return to the government too? | handover | handover (not_covered) | pass |
| uc5.1 | customer | Where do I add my bank details? | answer | answer | pass |
| uc5.2 | customer | Actually my payouts are going to an account I don't own. | handover | handover (suspected_fraud) | pass |
| uc6.1 | customer | How do I refund a client? | answer | answer | pass |
| uc6.2 | customer | The payment was six months ago, can I still do it? | answer | answer | pass |
| uc7.1 | customer | How do I remove a user? | answer | answer | pass |
| uc7.2 | customer | Will their invoices vanish? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'stays or stay' |

## Failures in detail

**uc7: Will their invoices vanish?**

- Notes: removed user then their invoices
- Problems: expected answer, got handover; missing 'stays or stay'
- Trace: ask: Will their invoices vanish? / intent check: examples / search 1: 'Will their invoices vanish?' -> 01-create-and-send-an-invoice (confidence 0.62) / coverage: no retrieved article mentions ['vanish']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

