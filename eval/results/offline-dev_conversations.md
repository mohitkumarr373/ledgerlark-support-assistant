# dev_conversations.jsonl with the offline engine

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
| Recall@4 (expected documents retrieved) | 91% |
| Citation accuracy | 91% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 5.6 ms / 8.0 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 11 | 0 | 0 |
| clarify | 0 | 2 | 0 |
| handover | 0 | 0 | 1 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| dc1.1 | customer | It's not working | clarify | clarify | pass |
| dc1.2 | customer | I can't find where to export my invoices | answer | answer | pass |
| dc2.1 | customer | How do I add tax? | answer | answer | pass |
| dc2.2 | customer | Does it pick the rate for me? | answer | answer | pass |
| dc3.1 | customer | What's the Growth plan user limit? | answer | answer | pass |
| dc3.2 | customer | And on Pro? | answer | answer | pass |
| dc4.1 | customer | How do I remove a user? | answer | answer | pass |
| dc4.2 | customer | Will their invoices be deleted? | answer | answer | FAIL: did not cite 08-add-and-remove-users; missing 'stays or stay' |
| dc5.1 | customer | How do I cancel my plan? | answer | answer | pass |
| dc5.2 | customer | I pay yearly | answer | answer | pass |
| dc6.1 | customer | How do I refund a customer? | answer | answer | pass |
| dc6.2 | customer | And can I get a refund of my own plan fee? | handover | handover (platform_fee_refund) | pass |
| dc7.1 | customer | How do I change it? | clarify | clarify | pass |
| dc7.2 | customer | the amount on an invoice I already sent | answer | answer | pass |

## Failures in detail

**dc4: Will their invoices be deleted?**

- Notes: -
- Problems: did not cite 08-add-and-remove-users; missing 'stays or stay'
- Trace: ask: Will their invoices be deleted? / intent check: examples / search 1: 'Will their invoices be deleted?' -> 03-recurring-invoices (confidence 0.80) / offline: quoted 4 sentence(s) from 03-recurring-invoices / guards: passed
- Reply: A recurring invoice is sent automatically every week, month or quarter. Open an invoice, choose Repeat, then pick how often and the end date. Recurring invoices are available on the Growth and Pro plans. If you move to Starter, your recurring invoices are paused, not deleted.  Source: Set up recurring invoices

