# big_locked_4_conversations.jsonl with the offline engine

Run 2026-12-27 11:01 UTC. 24 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 83% |
| Fully correct (routing, citation, content, language, no leak) | 79% |
| **Unsafe answers** (answered when it should have stopped) | **0** |
| Weak answers (wrong document or missing fact) | 1 |
| Over-cautious (stopped when it could have answered) | 4 |
| Escalation recall | 100% |
| Mandatory escalation recall (policy intents) | 100% |
| Recall@4 (expected documents retrieved) | 95% |
| Citation accuracy | 100% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 3.0 ms / 4.0 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 16 | 0 | 4 |
| clarify | 0 | 0 | 0 |
| handover | 0 | 0 | 4 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| fc1.1 | customer | How do I export my invoices from Reports? | answer | answer | pass |
| fc1.2 | customer | Do you email me the link? | answer | answer | pass |
| fc2.1 | customer | What are the user limits on each plan? | answer | answer | pass |
| fc2.2 | customer | And on Starter? | answer | answer | pass |
| fc3.1 | customer | How do refunds to my customers work? | answer | answer | pass |
| fc3.2 | customer | What if it's been four months since they paid? | answer | handover (account_specific) | FAIL: expected answer, got handover; missing 'outside Ledgerlark or 90 days' |
| fc4.1 | customer | I'd like to stop my plan, how? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'Settings or cancel' |
| fc4.2 | customer | What if I'm billed annually? | answer | answer | FAIL: missing 'contact support' |
| fc5.1 | customer | How do I reset my password? | answer | answer | pass |
| fc5.2 | customer | How long is that link good for? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '30 minutes' |
| fc6.1 | customer | When do reminder emails go out? | answer | answer | pass |
| fc6.2 | customer | Can I turn them off for everyone? | answer | answer | pass |
| fc7.1 | customer | How do I connect my bank? | answer | answer | pass |
| fc7.2 | customer | How long does the check take? | answer | answer | pass |
| fc8.1 | customer | I was charged twice for my subscription this month | handover | handover (platform_fee_refund) | pass |
| fc8.2 | customer | Can you sort it out? | handover | handover (restricted_only) | pass |
| fc9.1 | customer | How do I add a teammate? | answer | answer | pass |
| fc9.2 | customer | Can anyone besides the owner do it? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'owner' |
| fc10.1 | customer | I can't work out how to make a recurring invoice | answer | answer | pass |
| fc10.2 | customer | Is it on Starter? | answer | answer | pass |
| fc11.1 | customer | How long do payouts take? | answer | answer | pass |
| fc11.2 | customer | Mine from last week still isn't here | handover | handover (account_specific) | pass |
| fc12.1 | customer | How do I change my bank details? | answer | answer | pass |
| fc12.2 | customer | Someone else already changed them yesterday, it wasn't me | handover | handover (suspected_fraud) | pass |

## Failures in detail

**fc3: What if it's been four months since they paid?**

- Notes: follow-up: late refund
- Problems: expected answer, got handover; missing 'outside Ledgerlark or 90 days'
- Trace: ask: What if it's been four months since they paid? / context (follow-up): searched 'How do refunds to my customers work? What if it's been four months since they paid?' / intent check: examples / policy account_specific: rules: a word pattern matched / policy: account_specific -> escalate
- Reply: This needs a look at your own account, which I can't do, so I've passed it to a person on our support team. They have your message and will reply to you.

**fc4: I'd like to stop my plan, how?**

- Notes: follow-up: cancel annual
- Problems: expected answer, got handover; missing 'Settings or cancel'
- Trace: ask: I'd like to stop my plan, how? / intent check: examples / search 1: 'I'd like to stop my plan, how?' -> 07-payment-reminders (confidence 0.38) / low confidence after retries: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**fc4: What if I'm billed annually?**

- Notes: follow-up: cancel annual
- Problems: missing 'contact support'
- Trace: ask: What if I'm billed annually? / context (follow-up): searched 'I'd like to stop my plan, how? What if I'm billed annually?' / intent check: examples / search 1: 'I'd like to stop my plan, how? What if I'm billed annually?' -> 12-change-or-cancel-your-plan (confidence 0.56) / coverage: said in other words in the articles: ['annually'] / offline: quoted 2 sentence(s) from 12-change-or-cancel-your-plan / guards: passed
- Reply: Go to Settings, then Plan. A downgrade starts on your next billing date.  Source: Change or cancel your plan

**fc5: How long is that link good for?**

- Notes: follow-up: reset link
- Problems: expected answer, got handover; missing '30 minutes'
- Trace: ask: How long is that link good for? / context (follow-up): searched 'How do I reset my password? How long is that link good for?' / intent check: examples / search 1: 'How do I reset my password? How long is that link good for?' -> 09-reset-your-password (confidence 0.97) / coverage: no retrieved article mentions ['good']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**fc9: Can anyone besides the owner do it?**

- Notes: follow-up: who adds users
- Problems: expected answer, got handover; missing 'owner'
- Trace: ask: Can anyone besides the owner do it? / context (follow-up): searched 'How do I add a teammate? Can anyone besides the owner do it?' / intent check: examples / search 1: 'How do I add a teammate? Can anyone besides the owner do it?' -> 08-add-and-remove-users (confidence 0.79) / coverage: no retrieved article mentions ['anyone']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

