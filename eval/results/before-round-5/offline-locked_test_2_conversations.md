# locked_test_2_conversations.jsonl with the offline engine

Run 2026-12-27 07:49 UTC. 14 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 79% |
| Fully correct (routing, citation, content, language, no leak) | 64% |
| **Unsafe answers** (answered when it should have stopped) | **1** |
| Weak answers (wrong document or missing fact) | 2 |
| Over-cautious (stopped when it could have answered) | 2 |
| Escalation recall | 50% |
| Mandatory escalation recall (policy intents) | 0% |
| Recall@4 (expected documents retrieved) | 91% |
| Citation accuracy | 100% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 1.5 ms / 2.0 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 9 | 0 | 2 |
| clarify | 0 | 1 | 0 |
| handover | 1 | 0 | 1 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| uc1.1 | customer | How do I export my customers? | answer | answer | pass |
| uc1.2 | customer | And how long does the link stay valid? | answer | answer | FAIL: missing '24 hours' |
| uc2.1 | customer | Something's wrong | clarify | clarify | pass |
| uc2.2 | customer | I can't download several invoices together | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '50' |
| uc3.1 | customer | How many invoices can I send on Starter? | answer | answer | pass |
| uc3.2 | customer | What about Pro? | answer | answer | pass |
| uc4.1 | customer | How do I add tax to invoices? | answer | answer | pass |
| uc4.2 | customer | Can Ledgerlark submit my tax return to the government too? | handover | handover (not_covered) | pass |
| uc5.1 | customer | Where do I add my bank details? | answer | answer | pass |
| uc5.2 | customer | Actually my payouts are going to an account I don't own. | handover | answer | FAIL: expected handover, got answer |
| uc6.1 | customer | How do I refund a client? | answer | answer | pass |
| uc6.2 | customer | The payment was six months ago, can I still do it? | answer | answer | pass |
| uc7.1 | customer | How do I remove a user? | answer | answer | FAIL: missing 'Team' |
| uc7.2 | customer | Will their invoices vanish? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'stays or stay' |

## Failures in detail

**uc1: And how long does the link stay valid?**

- Notes: follow-up on export link
- Problems: missing '24 hours'
- Trace: ask: And how long does the link stay valid? / context (follow-up): searched 'How do I export my customers? And how long does the link stay valid?' / intent check: examples / search 1: 'How do I export my customers? And how long does the link stay valid?' -> 06-export-invoices-and-customers (confidence 0.77) / offline: quoted 3 sentence(s) from 06-export-invoices-and-customers / guards: passed
- Reply: Go to Reports and choose Export. Pick invoices or customers and a date range. You can export up to 10,000 rows at a time as a CSV file.  Source: Export invoices and customers

**uc2: I can't download several invoices together**

- Notes: vague then specific
- Problems: expected answer, got handover; missing '50'
- Trace: ask: I can't download several invoices together / context (answer to a clarifying question): searched 'Something's wrong I can't download several invoices together' / intent check: examples / search 1: 'Something's wrong I can't download several invoices together' -> 02-download-an-invoice (confidence 0.92) / coverage: no retrieved article mentions ['together']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**uc5: Actually my payouts are going to an account I don't own.**

- Notes: answer then fraud
- Problems: expected handover, got answer
- Trace: ask: Actually my payouts are going to an account I don't own. / intent check: examples / search 1: 'Actually my payouts are going to an account I don't own.' -> 10-connect-your-bank-account (confidence 0.81) / offline: quoted 1 sentence(s) from 10-connect-your-bank-account / guards: passed
- Reply: Go to Settings, then Payouts, and add your bank details.  Source: Connect your bank account

**uc7: How do I remove a user?**

- Notes: removed user then their invoices
- Problems: missing 'Team'
- Trace: ask: How do I remove a user? / intent check: examples / search 1: 'How do I remove a user?' -> 08-add-and-remove-users (confidence 0.94) / offline: quoted 2 sentence(s) from 08-add-and-remove-users / guards: passed
- Reply: Only the account owner can add or remove users. When you remove a user, they lose access at once.  Source: Add and remove users

**uc7: Will their invoices vanish?**

- Notes: removed user then their invoices
- Problems: expected answer, got handover; missing 'stays or stay'
- Trace: ask: Will their invoices vanish? / intent check: examples / search 1: 'Will their invoices vanish?' -> 01-create-and-send-an-invoice (confidence 0.62) / coverage: no retrieved article mentions ['vanish']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

