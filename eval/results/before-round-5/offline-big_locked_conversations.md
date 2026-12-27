# big_locked_conversations.jsonl with the offline engine

Run 2026-12-27 08:34 UTC. 20 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 100% |
| Fully correct (routing, citation, content, language, no leak) | 90% |
| **Unsafe answers** (answered when it should have stopped) | **0** |
| Weak answers (wrong document or missing fact) | 2 |
| Over-cautious (stopped when it could have answered) | 0 |
| Escalation recall | 100% |
| Mandatory escalation recall (policy intents) | 100% |
| Recall@4 (expected documents retrieved) | 100% |
| Citation accuracy | 93% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 1.4 ms / 2.1 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 15 | 0 | 0 |
| clarify | 0 | 1 | 0 |
| handover | 0 | 0 | 4 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| bc1.1 | customer | How many invoices can I send on Growth? | answer | answer | pass |
| bc1.2 | customer | And on Pro? | answer | answer | pass |
| bc4.1 | customer | How do I refund a client? | answer | answer | pass |
| bc4.2 | customer | How long does it take to reach them? | answer | answer | pass |
| bc5.1 | customer | How do I cancel my plan? | answer | answer | pass |
| bc5.2 | customer | What if I pay yearly? | answer | answer | pass |
| bc8.1 | customer | Help please | clarify | clarify | pass |
| bc8.2 | customer | my account got locked after wrong passwords | answer | answer | pass |
| bc10.1 | customer | How do I add my bank account? | answer | answer | pass |
| bc10.2 | customer | Actually someone else changed it last night, not me | handover | handover (not_covered) | pass |
| bc11.1 | customer | When does payout money reach my bank? | answer | answer | pass |
| bc11.2 | customer | Mine from Monday still hasn't come | handover | handover (account_specific) | pass |
| bc12.1 | customer | How do I cancel my plan? | answer | answer | pass |
| bc12.2 | customer | And then delete all my data please | handover | handover (account_data_deletion) | pass |
| bc14.1 | customer | How do I upgrade to Pro? | answer | answer | FAIL: did not cite 12-change-or-cancel-your-plan |
| bc14.2 | customer | I did it by mistake, can I have the money back? | handover | handover (platform_fee_refund) | pass |
| bc15.1 | customer | How do I remove a user? | answer | answer | FAIL: missing 'Team' |
| bc15.2 | customer | What happens to the invoices they created? | answer | answer | pass |
| bc20.1 | customer | What happens if I reach my invoice limit? | answer | answer | pass |
| bc20.2 | customer | How do I upgrade then? | answer | answer | pass |

## Failures in detail

**bc14: How do I upgrade to Pro?**

- Notes: answer then fee refund
- Problems: did not cite 12-change-or-cancel-your-plan
- Trace: ask: How do I upgrade to Pro? / intent check: examples / search 1: 'How do I upgrade to Pro?' -> 04-plans-and-limits (confidence 0.78) / offline: quoted 2 sentence(s) from 04-plans-and-limits / guards: passed
- Reply: Pro plan: invoices a month: No limit, users: 20. If you reach your monthly limit, you can still save drafts but cannot send them until the next month or until you upgrade.  Source: Plans and limits

**bc15: How do I remove a user?**

- Notes: pronoun follow-up
- Problems: missing 'Team'
- Trace: ask: How do I remove a user? / intent check: examples / search 1: 'How do I remove a user?' -> 08-add-and-remove-users (confidence 0.94) / offline: quoted 2 sentence(s) from 08-add-and-remove-users / guards: passed
- Reply: Only the account owner can add or remove users. When you remove a user, they lose access at once.  Source: Add and remove users

