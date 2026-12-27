from __future__ import annotations

import re
from dataclasses import dataclass

from .config import load_policies


@dataclass
class PolicyHit:
    intent: str
    action: str
    reason: str
    urgent: bool
    next_step: str
    reply: dict[str, str]


class PolicyEngine:
    def __init__(self, policies: list[dict] | None = None):
        self.policies = policies if policies is not None else load_policies()
        self._compiled = [
            (p, [re.compile(x, re.I) for x in p["patterns"]],
             [re.compile(x, re.I) for x in p.get("unless_patterns", [])],
             [re.compile(x, re.I) for x in p.get("even_if_patterns", [])])
            for p in self.policies
        ]

    @property
    def _by_intent(self) -> dict[str, dict]:
        return {p["intent"]: p for p in self.policies}

    @property
    def intents(self) -> list[str]:
        return [p["intent"] for p in self.policies]

    def check(self, text: str, role: str) -> PolicyHit | None:
        for policy, patterns, unless, even_if in self._compiled:
            if role not in policy.get("roles", [role]):
                continue
            if not any(p.search(text) for p in patterns):
                continue
            if any(u.search(text) for u in unless) and not any(e.search(text) for e in even_if):
                continue
            return self._hit(policy)
        return None

    def rule_hits(self, text: str, role: str) -> list[dict]:
        hits = []
        for policy, patterns, unless, even_if in self._compiled:
            if role not in policy.get("roles", [role]):
                continue
            if not any(p.search(text) for p in patterns):
                continue
            if any(u.search(text) for u in unless) and not any(e.search(text) for e in even_if):
                continue
            hits.append(policy)
        return hits

    def decide(self, text: str, role: str, votes: list | None = None) -> tuple[PolicyHit | None, list[str]]:
        found: dict[str, list[str]] = {}
        for v in votes or []:
            p = self._by_intent.get(v.intent)
            if p and role in p.get("roles", [role]):
                found.setdefault(v.intent, []).append(f"{v.source}: {v.reason}")
        for p in self.rule_hits(text, role):
            found.setdefault(p["intent"], []).append("rules: a word pattern matched")
        trace = [f"policy {i}: " + "; ".join(why) for i, why in found.items()]
        for p in self.policies:
            if p["intent"] in found:
                return self._hit(p), trace
        return None, trace

    def enforce_model_intents(self, intents: list[str], role: str) -> PolicyHit | None:
        for policy in self.policies:
            if policy["intent"] in intents and role in policy.get("roles", [role]):
                return self._hit(policy)
        return None

    @staticmethod
    def _hit(p: dict) -> PolicyHit:
        return PolicyHit(
            intent=p["intent"],
            action=p["action"],
            reason=p.get("reason", p["intent"]),
            urgent=bool(p.get("urgent", False)),
            next_step=p.get("next_step", ""),
            reply={"en": p.get("reply_en", ""), "hi-Latn": p.get("reply_hi_latn", p.get("reply_en", ""))},
        )
