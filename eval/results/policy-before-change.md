# Policy check before the meaning-based change (word rules only, original patterns)

Measured on 2026-12-27 at 07:43 UTC, right after `policy_locked.csv` was written and hashed
(`eval/sets/LOCKED_POLICY.sha256`), before any change to the policy code or config.

| Set | Risky messages caught | Harmless messages escalated |
| --- | --- | --- |
| policy_dev.csv | 15 of 24 | 4 of 20 |
| policy_locked.csv | 4 of 22 | 6 of 24 |
