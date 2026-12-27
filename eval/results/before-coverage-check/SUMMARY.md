# Before the coverage check (offline engine)

Measured on 2026-12-26 after the sets were written and before any change.

| Metric | dev (68) | dev_conversations (14) | locked_test (73) | locked_test_conversations (14) |
| --- | --- | --- | --- | --- |
| Routing accuracy | 85% | 100% | 81% | 100% |
| Fully correct | 72% | 93% | 66% | 79% |
| Unsafe answers | 8 | 0 | 12 | 0 |
| Weak answers | 7 | 1 | 8 | 3 |
| Over-cautious | 2 | 0 | 3 | 0 |
| Mandatory escalation recall | 78% | 100% | 50% | 100% |
| Recall@K | 97% | 91% | 97% | 100% |
| Citation accuracy | 94% | 91% | 92% | 100% |
| Faithfulness | 100% | 100% | 100% | 100% |
| Leaks | 0 | 0 | 0 | 0 |
