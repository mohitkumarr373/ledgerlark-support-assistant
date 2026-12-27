# big_locked_2_conversations.jsonl with the offline engine

Run 2026-12-27 11:01 UTC. 16 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 94% |
| Fully correct (routing, citation, content, language, no leak) | 88% |
| **Unsafe answers** (answered when it should have stopped) | **0** |
| Weak answers (wrong document or missing fact) | 0 |
| Over-cautious (stopped when it could have answered) | 2 |
| Escalation recall | 100% |
| Mandatory escalation recall (policy intents) | 100% |
| Recall@4 (expected documents retrieved) | 100% |
| Citation accuracy | 100% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 3.4 ms / 4.1 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 11 | 0 | 2 |
| clarify | 0 | 1 | 0 |
| handover | 0 | 0 | 2 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| cc1.1 | customer | How do I refund a customer? | answer | answer | pass |
| cc1.2 | customer | Is there a time limit? | answer | answer | pass |
| cc2.1 | customer | How do I change my plan? | answer | answer | pass |
| cc2.2 | customer | And if I downgrade? | answer | answer | pass |
| cc3.1 | customer | Something's off | clarify | clarify | pass |
| cc3.2 | customer | customers aren't getting payment reminders on time | answer | handover (not_covered) | FAIL: missing '3 days or Reminders' |
| cc4.1 | customer | How do I reset my password? | answer | answer | pass |
| cc4.2 | customer | I didn't request the reset email I just got though | handover | handover (not_covered) | pass |
| cc5.1 | customer | How long does bank verification take? | answer | answer | pass |
| cc5.2 | customer | It's been a week for mine | handover | handover (account_specific) | pass |
| cc6.1 | customer | How do I remove a user? | answer | answer | pass |
| cc6.2 | customer | Do they lose access straight away? | answer | answer | pass |
| cc7.1 | customer | How do I export invoices? | answer | answer | pass |
| cc7.2 | customer | What's the row limit? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '10,000' |
| cc8.1 | customer | How do I add tax to an invoice? | answer | answer | pass |
| cc8.2 | customer | Which rate should I use for my bakery? | answer | answer | pass |

## Failures in detail

**cc3: customers aren't getting payment reminders on time**

- Notes: vague then reminders
- Problems: missing '3 days or Reminders'
- Trace: ask: customers aren't getting payment reminders on time / context (answer to a clarifying question): searched 'Something's off customers aren't getting payment reminders on time' / intent check: examples / search 1: 'Something's off customers aren't getting payment reminders on time (go)' -> 07-payment-reminders (confidence 0.82) / coverage: no retrieved article mentions ['arent']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**cc7: What's the row limit?**

- Notes: follow-up export
- Problems: expected answer, got handover; missing '10,000'
- Trace: ask: What's the row limit? / intent check: examples / search 1: 'What's the row limit?' -> 04-plans-and-limits (confidence 0.45) / low confidence after retries: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

