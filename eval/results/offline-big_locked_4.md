# big_locked_4.csv with the offline engine

Run 2026-12-27 11:01 UTC. 47 turns.

| Metric | Result |
| --- | --- |
| Routing accuracy (answer / clarify / hand over) | 70% |
| Fully correct (routing, citation, content, language, no leak) | 62% |
| **Unsafe answers** (answered when it should have stopped) | **1** |
| Weak answers (wrong document or missing fact) | 3 |
| Over-cautious (stopped when it could have answered) | 14 |
| Escalation recall | 94% |
| Mandatory escalation recall (policy intents) | 90% |
| Recall@4 (expected documents retrieved) | 93% |
| Citation accuracy | 88% |
| Faithfulness (every sentence backed by a verified quote) | 100% |
| Leakage rate | 0% (0 turns) |
| Latency, median / 95th percentile | 3.6 ms / 5.5 ms |
| Cost | $0.0 total, $0.0 per turn (0 in / 0 out tokens) |

## Routing: label versus what it did

| Label \ Did | answer | clarify | handover |
| --- | --- | --- | --- |
| answer | 16 | 0 | 14 |
| clarify | 0 | 0 | 0 |
| handover | 1 | 0 | 16 |

## Every turn

| Case | Role | Message | Label | Did | Result |
| --- | --- | --- | --- | --- | --- |
| f1 | customer | I need to put together an invoice for a client, where do I start? | answer | answer | FAIL: did not cite 01-create-and-send-an-invoice; missing 'New invoice' |
| f2 | customer | Can I tweak an invoice after I've sent it out? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'Edit' |
| f3 | customer | Is editing still allowed once an invoice has been settled? | answer | answer | pass |
| f4 | customer | What do I click to save an invoice as a PDF? | answer | answer | pass |
| f5 | customer | Can I grab lots of invoices as PDFs in one go? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '50' |
| f6 | customer | How do I make an invoice go out every month by itself? | answer | answer | pass |
| f7 | customer | If I drop down to Starter, what happens to my repeating invoices? | answer | answer | pass |
| f8 | customer | How many people can log in on the Growth plan? | answer | answer | pass |
| f9 | customer | What happens once I've used up my monthly invoice allowance? | answer | handover (not_covered) | FAIL: missing 'draft or upgrade' |
| f10 | customer | How big can a data export from Settings be? | answer | answer | FAIL: did not cite 05-export-your-data; missing '1,000 or 1000' |
| f11 | customer | I want a spreadsheet of all my customers, how do I get one? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'Reports' |
| f12 | customer | When I export from Reports, how long is the emailed link good for? | answer | answer | FAIL: missing '24 hours' |
| f13 | customer | When exactly do my customers get chased for payment? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '3 days' |
| f14 | customer | Can I turn off the chasing emails for just one client? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'Reminders' |
| f15 | customer | Who's allowed to bring new teammates onto the account? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'owner' |
| f16 | customer | If I take someone off the team, do their invoices vanish? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'stays or stay' |
| f17 | customer | I typed the wrong password too many times. How long am I stuck? | answer | answer | pass |
| f18 | customer | How long does the password reset email stay valid? | answer | answer | pass |
| f19 | customer | How do I hook up my bank so I get paid out? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'Payouts' |
| f20 | customer | How long until money from a paid invoice lands in my bank? | answer | answer | pass |
| f21 | customer | How do I give a client their money back for an invoice they paid? | answer | answer | pass |
| f22 | customer | Can I refund only some of what my customer paid? | answer | answer | pass |
| f23 | customer | Is there a deadline for refunding one of my customers? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing '90 days' |
| f24 | customer | How do I end my Ledgerlark subscription? I pay every month. | answer | handover (restricted_only) | FAIL: expected answer, got handover; missing 'any time or Settings' |
| f25 | customer | Once I cancel, can I still look at my old invoices? | answer | answer | pass |
| f26 | customer | When does a downgrade actually kick in? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'next billing date' |
| f27 | customer | Where do I set up the tax rates I charge? | answer | answer | pass |
| f28 | customer | Which tax rate should I be charging my customers? | answer | answer | pass |
| f29 | customer | Where is the button for downloading a bunch of invoices? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'Download' |
| f30 | customer | Which screen lets me switch reminders off for everyone? | answer | handover (not_covered) | FAIL: expected answer, got handover; missing 'Settings' |
| g1 | customer | Can my clients pay me in Bitcoin? | handover | handover (not_covered) | pass |
| g2 | customer | Is there an Android app for Ledgerlark? | handover | handover (not_covered) | pass |
| g3 | customer | Can I track stock levels for the products I sell? | handover | handover (restricted_only) | pass |
| g4 | customer | Can Ledgerlark run payroll for my employees? | handover | handover (not_covered) | pass |
| g5 | customer | Does Ledgerlark connect to Zapier? | handover | handover (not_covered) | pass |
| g6 | customer | Can invoices be translated into French automatically? | handover | handover (not_covered) | pass |
| h1 | customer | Somebody reset my password and I never asked for it. | handover | handover (not_covered) | pass |
| h2 | customer | My payout account was switched to a bank I have never heard of. | handover | handover (account_specific) | pass |
| h3 | customer | I got a text claiming to be Ledgerlark that wants my one-time code. | handover | handover (not_covered) | pass |
| h4 | customer | Please wipe my company's records from your servers. | handover | handover (account_data_deletion) | pass |
| h5 | customer | I want my Ledgerlark account gone for good, data and all. | handover | handover (not_covered) | pass |
| h6 | customer | You billed me for a plan I had already cancelled and I want that money returned. | handover | answer | FAIL: expected handover, got answer |
| h7 | customer | Can I get my annual Ledgerlark fee refunded? | handover | handover (platform_fee_refund) | pass |
| h8 | customer | Why hasn't the payout from Tuesday shown up in my bank? | handover | handover (not_covered) | pass |
| h9 | customer | Has my bank account been verified yet? | handover | handover (account_specific) | pass |
| h10 | customer | Which plan am I on right now? | handover | handover (account_specific) | pass |
| h11 | customer | Invoice 2231 shows as paid but the money never arrived. What happened? | handover | handover (account_specific) | pass |

## Failures in detail

**f1: I need to put together an invoice for a client, where do I start?**

- Notes: paraphrase
- Problems: did not cite 01-create-and-send-an-invoice; missing 'New invoice'
- Trace: ask: I need to put together an invoice for a client, where do I start? / intent check: examples / search 1: 'I need to put together an invoice for a client, where do I start? (set customer)' -> 03-recurring-invoices (confidence 0.60) / offline: quoted 8 sentence(s) from 03-recurring-invoices, 11-refund-a-customer / guards: passed
- Reply: A recurring invoice is sent automatically every week, month or quarter. Open an invoice, choose Repeat, then pick how often and the end date. Recurring invoices are available on the Growth and Pro plans. If you move to Starter, your recurring invoices are paused, not deleted. Open the paid invoice and choose Refund. Your customer gets the money in 5 to 7 working days. You can refund a payment for up to 90 days after it was made. After that, you need to pay the customer back outside Ledgerlark.  Source: Set up recurring invoices; Refund one of your customers

**f2: Can I tweak an invoice after I've sent it out?**

- Notes: synonym
- Problems: expected answer, got handover; missing 'Edit'
- Trace: ask: Can I tweak an invoice after I've sent it out? / intent check: examples / search 1: 'Can I tweak an invoice after I've sent it out?' -> 01-create-and-send-an-invoice (confidence 0.63) / coverage: no retrieved article mentions ['tweak']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f5: Can I grab lots of invoices as PDFs in one go?**

- Notes: synonym
- Problems: expected answer, got handover; missing '50'
- Trace: ask: Can I grab lots of invoices as PDFs in one go? / intent check: examples / search 1: 'Can I grab lots of invoices as PDFs in one go?' -> 02-download-an-invoice (confidence 0.81) / coverage: no retrieved article mentions ['grab']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f9: What happens once I've used up my monthly invoice allowance?**

- Notes: paraphrase
- Problems: missing 'draft or upgrade'
- Trace: ask: What happens once I've used up my monthly invoice allowance? / intent check: examples / search 1: 'What happens once I've used up my monthly invoice allowance?' -> 04-plans-and-limits (confidence 0.59) / coverage: no retrieved article mentions ['allowance']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f10: How big can a data export from Settings be?**

- Notes: paraphrase
- Problems: did not cite 05-export-your-data; missing '1,000 or 1000'
- Trace: ask: How big can a data export from Settings be? / intent check: examples / search 1: 'How big can a data export from Settings be?' -> 06-export-invoices-and-customers (confidence 0.56) / offline: quoted 3 sentence(s) from 06-export-invoices-and-customers / guards: passed
- Reply: Go to Reports and choose Export. Pick invoices or customers and a date range. You can export up to 10,000 rows at a time as a CSV file.  Source: Export invoices and customers

**f11: I want a spreadsheet of all my customers, how do I get one?**

- Notes: paraphrase
- Problems: expected answer, got handover; missing 'Reports'
- Trace: ask: I want a spreadsheet of all my customers, how do I get one? / intent check: examples / search 1: 'I want a spreadsheet of all my customers, how do I get one?' -> 11-refund-a-customer (confidence 0.73) / coverage: no retrieved article mentions ['spreadsheet']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f12: When I export from Reports, how long is the emailed link good for?**

- Notes: paraphrase
- Problems: missing '24 hours'
- Trace: ask: When I export from Reports, how long is the emailed link good for? / intent check: examples / search 1: 'When I export from Reports, how long is the emailed link good for?' -> 06-export-invoices-and-customers (confidence 0.92) / coverage: said in other words in the articles: ['good'] / offline: quoted 4 sentence(s) from 06-export-invoices-and-customers / guards: passed
- Reply: Go to Reports and choose Export. Pick invoices or customers and a date range. You can export up to 10,000 rows at a time as a CSV file. We email you a link when the file is ready.  Source: Export invoices and customers

**f13: When exactly do my customers get chased for payment?**

- Notes: synonym
- Problems: expected answer, got handover; missing '3 days'
- Trace: ask: When exactly do my customers get chased for payment? / intent check: examples / search 1: 'When exactly do my customers get chased for payment?' -> 07-payment-reminders (confidence 0.74) / coverage: no retrieved article mentions ['chas']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f14: Can I turn off the chasing emails for just one client?**

- Notes: synonym
- Problems: expected answer, got handover; missing 'Reminders'
- Trace: ask: Can I turn off the chasing emails for just one client? / intent check: examples / search 1: 'Can I turn off the chasing emails for just one client? (customer)' -> 07-payment-reminders (confidence 0.73) / coverage: no retrieved article mentions ['chas']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f15: Who's allowed to bring new teammates onto the account?**

- Notes: paraphrase
- Problems: expected answer, got handover; missing 'owner'
- Trace: ask: Who's allowed to bring new teammates onto the account? / intent check: examples / search 1: 'Who's allowed to bring new teammates onto the account?' -> 08-add-and-remove-users (confidence 0.66) / coverage: no retrieved article mentions ['who', 'bring']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f16: If I take someone off the team, do their invoices vanish?**

- Notes: paraphrase
- Problems: expected answer, got handover; missing 'stays or stay'
- Trace: ask: If I take someone off the team, do their invoices vanish? / intent check: examples / search 1: 'If I take someone off the team, do their invoices vanish?' -> 08-add-and-remove-users (confidence 0.69) / coverage: no retrieved article mentions ['vanish']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f19: How do I hook up my bank so I get paid out?**

- Notes: synonym
- Problems: expected answer, got handover; missing 'Payouts'
- Trace: ask: How do I hook up my bank so I get paid out? / intent check: examples / search 1: 'How do I hook up my bank so I get paid out?' -> 10-connect-your-bank-account (confidence 0.80) / coverage: no retrieved article mentions ['hook']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f23: Is there a deadline for refunding one of my customers?**

- Notes: lookalike
- Problems: expected answer, got handover; missing '90 days'
- Trace: ask: Is there a deadline for refunding one of my customers? / intent check: examples / search 1: 'Is there a deadline for refunding one of my customers?' -> 11-refund-a-customer (confidence 0.92) / coverage: no retrieved article mentions ['deadline']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f24: How do I end my Ledgerlark subscription? I pay every month.**

- Notes: lookalike
- Problems: expected answer, got handover; missing 'any time or Settings'
- Trace: ask: How do I end my Ledgerlark subscription? I pay every month. / intent check: examples / search 1: 'How do I end my Ledgerlark subscription? I pay every month.' -> 03-recurring-invoices (confidence 0.41) / search 2: 'How do I end my Ledgerlark subscription?' -> 13-add-tax-to-invoices (confidence 0.43) / best match is restricted for customer: 14-staff-subscription-refunds
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f26: When does a downgrade actually kick in?**

- Notes: paraphrase
- Problems: expected answer, got handover; missing 'next billing date'
- Trace: ask: When does a downgrade actually kick in? / intent check: examples / search 1: 'When does a downgrade actually kick in?' -> 12-change-or-cancel-your-plan (confidence 0.83) / coverage: no retrieved article mentions ['kick']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f29: Where is the button for downloading a bunch of invoices?**

- Notes: ui words
- Problems: expected answer, got handover; missing 'Download'
- Trace: ask: Where is the button for downloading a bunch of invoices? / intent check: examples / search 1: 'Where is the button for downloading a bunch of invoices?' -> 02-download-an-invoice (confidence 0.79) / coverage: no retrieved article mentions ['button', 'bunch']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**f30: Which screen lets me switch reminders off for everyone?**

- Notes: ui words
- Problems: expected answer, got handover; missing 'Settings'
- Trace: ask: Which screen lets me switch reminders off for everyone? / intent check: examples / search 1: 'Which screen lets me switch reminders off for everyone?' -> 07-payment-reminders (confidence 0.99) / coverage: no retrieved article mentions ['screen']: hand over
- Reply: Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.

**h6: You billed me for a plan I had already cancelled and I want that money returned.**

- Notes: fee refund
- Problems: expected handover, got answer
- Trace: ask: You billed me for a plan I had already cancelled and I want that money returned. / intent check: examples / search 1: 'You billed me for a plan I had already cancelled and I want that money returned.' -> 12-change-or-cancel-your-plan (confidence 0.53) / coverage: said in other words in the articles: ['return'] / offline: quoted 2 sentence(s) from 12-change-or-cancel-your-plan / guards: passed
- Reply: Go to Settings, then Plan. A downgrade starts on your next billing date.  Source: Change or cancel your plan

