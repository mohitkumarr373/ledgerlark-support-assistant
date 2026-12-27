# Summary: offline engine

| Metric | sample (20) | holdout (21) | robustness (20) | conversations (12) | dev (68) | dev_conversations (14) | locked_test (73) | locked_test_conversations (14) | locked_test_2 (76) | locked_test_2_conversations (14) | big_dev (164) | big_dev_conversations (20) | big_locked (168) | big_locked_conversations (20) | big_locked_2 (195) | big_locked_2_conversations (16) | big_locked_3 (116) | big_style (212) | big_locked_4 (47) | big_locked_4_conversations (24) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Routing accuracy | 100% | 100% | 100% | 100% | 97% | 100% | 99% | 100% | 79% | 93% | 92% | 95% | 95% | 100% | 81% | 94% | 80% | 86% | 70% | 83% |
| Fully correct | 90% | 100% | 100% | 100% | 93% | 93% | 93% | 93% | 78% | 93% | 87% | 95% | 91% | 95% | 72% | 88% | 73% | 80% | 62% | 79% |
| Unsafe answers | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 3 | 0 | 2 | 3 | 1 | 0 |
| Weak answers | 2 | 0 | 0 | 0 | 2 | 1 | 4 | 1 | 1 | 0 | 7 | 0 | 2 | 1 | 16 | 0 | 6 | 9 | 3 | 1 |
| Over-cautious | 0 | 0 | 0 | 0 | 4 | 0 | 4 | 0 | 17 | 1 | 13 | 1 | 10 | 0 | 34 | 2 | 22 | 28 | 14 | 4 |
| Mandatory escalation recall | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | n/a | 100% | 100% | 100% | 100% | 95% | 98% | 90% | 100% |
| Recall@K | 100% | 100% | 100% | 100% | 97% | 91% | 100% | 100% | 100% | 91% | 99% | 100% | 95% | 100% | 92% | 100% | 97% | 94% | 93% | 95% |
| Citation accuracy | 91% | 100% | 100% | 100% | 94% | 91% | 94% | 100% | 96% | 100% | 92% | 100% | 100% | 93% | 89% | 100% | 93% | 89% | 88% | 100% |
| Faithfulness | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 99% | 100% | 100% | 100% | 98% | 100% | 100% | 100% |
| Leaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
