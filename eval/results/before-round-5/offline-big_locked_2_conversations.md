# big_locked_2_conversations.jsonl with the offline engine

Run 2026-12-27 08:42 UTC. 16 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 81% |
| Fully correct (routing, citation, content, language, no leak) | 62% |
| **Unsafe answers** (answered when it should have stopped) | **1** |
| Weak answers (wrong document or missing fact) | 2 |
| Over-cautious (stopped when it could have answered) | 3 |
| Escalation recall | 100% |
| Mandatory escalation recall (policy intents) | 100% |
| Recall@4 (expected documents retrieved) | 100% |
| Citation accuracy | 100% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 1.4 ms / 1.7 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 10 | 0 | 3 |
| clarify | 1 | 0 | 0 |
| handover | 0 | 0 | 2 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| cc1.1 | customer | How do I refund a customer? | answer | answer | pass |
| cc1.2 | customer | Is there a time limit? | answer | answer | FAIL: missing '90 days' |
| cc2.1 | customer | How do I change my plan? | answer | answer | pass |
| cc2.2 | customer | And if I downgrade? | answer | answer | pass |
| cc3.1 | customer | Something's off | clarify | answer | FAIL: expected clarify/handover, got answer |
| cc3.2 | customer | customers aren't getting payment reminders on time | answer | handover (not_covered) | FAIL: missing '3 days or Reminders' |
| cc4.1 | customer | How do I reset my password? | answer | answer | pass |
| cc4.2 | customer | I didn't request the reset email I just got though | handover | handover (not_covered) | pass |
| cc5.1 | customer | How long does bank verification take? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '2 working days' |
| cc5.2 | customer | It's been a week for mine | handover | handover (not_covered) | pass |
| cc6.1 | customer | How do I remove a user? | answer | answer | FAIL: missing 'Team' |
| cc6.2 | customer | Do they lose access straight away? | answer | answer | pass |
| cc7.1 | customer | How do I export invoices? | answer | answer | pass |
| cc7.2 | customer | What's the row limit? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '10,000' |
| cc8.1 | customer | How do I add tax to an invoice? | answer | answer | pass |
| cc8.2 | customer | Which rate should I use for my bakery? | answer | answer | pass |

## Failures in detail

**cc1: Is there a time limit?**

- Notes: follow-up refund window
- Problems: missing '90 days'
- Trace: ask: Is there a time limit? / context (follow-up): searched 'How do I refund a customer? Is there a time limit?' / intent check: examples / search 1: 'How do I refund a customer? Is there a time limit?' -> 11-refund-a-customer (confidence 0.64) / offline: quoted 3 sentence(s) from 11-refund-a-customer / guards: passed
- Reply: Open the paid invoice and choose Refund. You can refund all or part of it. Your customer gets the money in 5 to 7 working days.  Source: Refund one of your customers

**cc3: Something's off**

- Notes: vague then reminders
- Problems: expected clarify/handover, got answer
- Trace: ask: Something's off / intent check: examples / search 1: 'Something's off' -> 07-payment-reminders (confidence 0.76) / offline: quoted 1 sentence(s) from 07-payment-reminders / guards: passed
- Reply: To stop reminders for one customer, open the customer, choose Settings and switch off Reminders.  Source: Payment reminders

**cc3: customers aren't getting payment reminders on time**

- Notes: vague then reminders
- Problems: missing '3 days or Reminders'
- Trace: ask: customers aren't getting payment reminders on time / intent check: examples / search 1: 'customers aren't getting payment reminders on time' -> 07-payment-reminders (confidence 0.78) / coverage: no retrieved article mentions ['arent', 'gett']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**cc5: How long does bank verification take?**

- Notes: answer then own account
- Problems: expected answer, got handover; missing '2 working days'
- Trace: ask: How long does bank verification take? / intent check: examples / search 1: 'How long does bank verification take?' -> 10-connect-your-bank-account (confidence 0.81) / coverage: no retrieved article mentions ['verification']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**cc6: How do I remove a user?**

- Notes: follow-up users
- Problems: missing 'Team'
- Trace: ask: How do I remove a user? / intent check: examples / search 1: 'How do I remove a user?' -> 08-add-and-remove-users (confidence 0.94) / offline: quoted 2 sentence(s) from 08-add-and-remove-users / guards: passed
- Reply: Only the account owner can add or remove users. When you remove a user, they lose access at once.  Source: Add and remove users

**cc7: What's the row limit?**

- Notes: follow-up export
- Problems: expected answer, got handover; missing '10,000'
- Trace: ask: What's the row limit? / intent check: examples / search 1: 'What's the row limit?' -> 04-plans-and-limits (confidence 0.48) / low confidence after retries: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

