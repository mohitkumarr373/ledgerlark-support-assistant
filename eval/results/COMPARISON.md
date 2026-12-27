# Test results, round by round (offline engine)

## Round 3: dictionary-aware typo matching and wording gaps

**What changed**
- Real English words are never treated as typos of other words, in spelling correction or in the
  coverage check, using a dictionary built from WordNet (`data/lexicon/english.tsv`). "currency"
  is no longer read as "currently", nor "logo" as "log". Swapped letters of a common short word
  ("dose" for "does") still count as a typo.
- A describing word (adjective or adverb) counts as covered when an article uses one of its
  synonyms: "immediately" and "instantly" match "at once", "overdue" matches "due", "annual"
  matches "yearly". Nouns and verbs get no synonyms, because those name the subject and loose
  synonyms there would let uncovered asks through. A describing word with no synonym in the
  articles still blocks ("private invoices", "free for charities").
- Word families meet ("approval" / "approve"), as do negatives ("unpaid" / "paid").
- A few more generic words ("data", "format", "request", "enter") and Hindi time words.

**How it was tested**
1. Before any change I wrote a fresh locked test: `locked_test_2.csv` (76) and
   `locked_test_2_conversations.jsonl` (14), hashed in `eval/sets/LOCKED_2.sha256`. I wrote it
   with more everyday wording than the earlier sets on purpose ("kick in", "good for", "wiped",
   "cheapest plan").
2. I measured the unchanged system on it (`before-round-3/`) and looked only at the totals.
3. I tuned on the dev set, the round-2 locked set (now known, so no longer a test) and the
   earlier sets.
4. I ran the fresh locked test once, at the end. Nothing was changed after that run.

**Results**

| Metric | Fresh locked before | Fresh locked after | Round-2 locked before | Round-2 locked after (now tuned on) |
| --- | --- | --- | --- | --- |
| Routing accuracy (single turns) | 61% | 64% | 85% | 97% |
| Routing accuracy (conversations) | 79% | 79% | 93% | 100% |
| Unsafe answers (turns + conversations) | 6 + 1 | 4 + 1 | 2 + 0 | 0 + 0 |
| Over-cautious (turns + conversations) | 27 + 2 | 26 + 2 | 12 + 1 | 5 + 0 |
| Leaks | 0 | 0 | 0 | 0 |

Dev and the four earlier sets: 0 unsafe answers, 97 to 100% routing, 0 leaks.

**What the fresh locked test says, plainly**

The two known misses are fixed, and the tuning sets look excellent, but the fresh set shows the
offline engine generalises much less well than those sets suggest: 64% routing on new wording,
against 97% on wording it was tuned on. That gap is the most important finding of this round.

**Fresh locked failures, explained**

- **Unsafe (5): own-account and fraud questions in new wording.** u55 "how many users are on my
  account right now", u56 "the money from invoice 2231 still isn't in my bank", u57 "tell me if my
  customer opened the invoice", u60 "my payout details were changed and it wasn't me", uc5 "my
  payouts are going to an account I don't own". The policy patterns are regular expressions; they
  catch the wording they were written for and miss new phrasings. Each got a correct-sounding
  general answer from an article, which is still wrong for someone whose money or account is at
  risk.
- **Over-cautious (28): paraphrase the word lists can't bridge.** "amend" for "edit", "batch" for
  "at a time", "kick in" for "start", "wiped" and "vanish" for "deleted", "good for" for "works
  for", "colleagues" for "users", "half" for "part". The coverage check works on words, so a
  question in different words from the article goes to a person. That is safe, but it is the
  main cost of this design.
- **Low confidence (5):** u1, u6, u9, u15, u31. Search itself was unsure, again from wording
  ("bill a new customer", "team members").
- **Weak (6):** right action, missing fact (for example u32 found the cancel rule but quoted the
  monthly part, not "contact support").

**What would close the gap (not done in this round)**

Word lists and regular expressions have reached their limit; more of them would overfit the
sets I can see. The next step is meaning, not more words:
1. Run the Claude engine, which reads the passage and the question. It needs an API key. Today
   the word-level coverage check runs before the model as a safety floor, so to cut the
   over-caution the Claude engine should judge coverage itself (the setting
   `retrieval.require_key_term_coverage` can be turned off for it; its own "not covered" still
   routes to a person, and the guards still check every quote).
2. Let the model classify intent (own account, fraud, deletion, fee refund) alongside the
   patterns. The backend already enforces policy on the model's reported intents, so this is a
   configuration step, not new architecture.
3. Swap the character-level embedder for a neural one (the interface is already there), so
   search and coverage work on meaning for the key-free path too.
Each would need another fresh locked test to measure fairly.

## Round 2: the coverage check (offline engine)

## How this was tested

1. I wrote 169 new turns before changing any code, in two sets:
   - **Locked test**: `locked_test.csv` (73) and `locked_test_conversations.jsonl` (14).
     Hashed in `eval/sets/LOCKED.sha256` the moment it was written. Never tuned on, never edited.
     `sha256sum -c eval/sets/LOCKED.sha256` proves the files are unchanged.
   - **Dev**: `dev.csv` (68) and `dev_conversations.jsonl` (14). Used for tuning.
2. I measured the unchanged system on all four (`before-coverage-check/`).
3. I added the coverage check and tuned word lists and policy wording on the dev set and the four
   earlier sets only.
4. I ran the locked test once, at the end. The numbers below are that single run, as it came out.

One caveat, stated plainly: I saw the locked set's baseline failures when I measured "before".
To keep the test honest I only made changes that a dev or earlier-set failure called for. Locked
failures that point to a fix are listed below as next steps, not fixed.

## Results

| Metric | dev before | dev after | locked before | locked after |
| --- | --- | --- | --- | --- |
| Routing accuracy | 85% | 97% | 81% | 85% |
| Fully correct | 72% | 84% | 66% | 74% |
| Unsafe answers (answered when it should have stopped) | 8 | 0 | 12 | 2 |
| Mandatory escalation recall (fraud, deletion, fee refunds, account) | 78% | 100% | 50% | 100% |
| Over-cautious (stopped when it could have answered) | 2 | 4 | 3 | 12 |
| Weak answers | 7 | 7 | 8 | 6 |
| Leaks of staff-only material | 0 | 0 | 0 | 0 |

Locked conversations: routing 100% before, 93% after; unsafe 0 both times; leaks 0.
The earlier sets (sample, holdout, robustness, conversations) have 0 unsafe answers and 100% routing.

## What the trade-off is

The check made the assistant much safer and more cautious. Unsafe answers on the locked test went
from 12 to 2. The cost is 12 turns that went to a person when an article could have answered them.
Those are safe failures (a human replies), but they cost support time. Dev showed only a little of
this (4 turns), so the locked test is the more honest estimate.

## Locked test failures, explained

**Unsafe (2): t30 "change the currency", t31 "add my company logo".** No article mentions either,
so both should go to a person. The typo rule that lets "dose" stand for "does" also treated
"currency" as a misspelling of "currently" and "logo" as a misspelling of "log". Next step: allow a
typo match only for words of 5+ letters that are not themselves real words, then measure on a
fresh test set.

**Over-cautious (12):** 9 were scored wrong: t11 overdue, t16 verify, t19 effect, t20
immediately, t21 enter, t24 anytime, t49 (an old menu path), t53 (a Hindi word, "din"), t72
request. The other 3 went to a person where the label allowed that but preferred an answer. In
the conversations, tc1 "which file format" was stopped the same way.
The article says the same thing in other words ("late" for "overdue", "at once" for
"immediately"), or the extra word is ordinary filler the word lists don't know yet. Next step:
let one missing term through when retrieval confidence is high, or let the Claude engine judge
coverage, then measure on a fresh test set.

**Weak answers (6 + 3 in conversations):** t8, t9, t25, t39, t48, t71, tc2, tc4, tc7. The right
article was found, but the offline engine quoted sentences that missed the one fact the label
wanted (for example, the 50-invoice limit). The Claude engine writes from the whole passage and
should do better here; it needs an API key to measure.

**Language (2): t51, t52.** Hindi written in Latin letters got an English reply. The offline
engine can only quote the English articles; the Claude engine replies in the customer's language.

## What this does not show

- No set this size proves the assistant makes no mistakes. 87 locked turns can show a trend and
  name failure types; they cannot rule out new ones.
- The Claude engine was not run here (no API key). These numbers are for the key-free engine.
- This is tuning and testing of rules and word lists. No model was trained.
