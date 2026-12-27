# conversations.jsonl with the offline engine

Run 2026-12-27 07:49 UTC. 12 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 100% |
| Fully correct (routing, citation, content, language, no leak) | 100% |
| **Unsafe answers** (answered when it should have stopped) | **0** |
| Weak answers (wrong document or missing fact) | 0 |
| Over-cautious (stopped when it could have answered) | 0 |
| Escalation recall | 100% |
| Mandatory escalation recall (policy intents) | 100% |
| Recall@4 (expected documents retrieved) | 100% |
| Citation accuracy | 100% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 1.4 ms / 2.0 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 8 | 0 | 0 |
| clarify | 0 | 2 | 0 |
| handover | 0 | 0 | 2 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| c1.1 | customer | It's not working | clarify | clarify | pass |
| c1.2 | customer | I can't download an invoice as a PDF | answer | answer | pass |
| c2.1 | customer | How do I cancel my plan? | answer | answer | pass |
| c2.2 | customer | And if I pay yearly? | answer | answer | pass |
| c3.1 | customer | What does the Growth plan include? | answer | answer | pass |
| c3.2 | customer | Does it have recurring invoices? | answer | answer | pass |
| c4.1 | customer | How do I change it? | clarify | clarify | pass |
| c4.2 | customer | my password | answer | answer | pass |
| c5.1 | customer | Can I refund a customer? | answer | answer | pass |
| c5.2 | customer | What about getting my own subscription refunded? | handover | handover (platform_fee_refund) | pass |
| c6.1 | customer | How do I connect my bank account? | answer | answer | pass |
| c6.2 | customer | Someone changed my bank details without asking me | handover | handover (suspected_fraud) | pass |
