from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone

from .dialogue import Conversation
from .schema import Handoff, PartResult, Principal

_AMOUNT = re.compile(r"(?:Rs\.?|₹|INR|\$|USD)\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:rupees|rs|dollars)", re.I)
_WHEN = re.compile(
    r"\b(today|yesterday|tomorrow|last (?:week|month|year)|this (?:week|month)|\w+ (?:days?|weeks?|months?) ago|"
    r"(?:mon|tues|wednes|thurs|fri|satur|sun)day|\d{1,2} (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*)\b",
    re.I,
)
_PLAN = re.compile(r"\b(starter|growth|pro)\b(?: plan)?", re.I)
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")


def collect_facts(texts: list[str]) -> dict:
    blob = " ".join(texts)
    return {
        "amounts": sorted(set(m.group(0).strip() for m in _AMOUNT.finditer(blob))),
        "when": sorted(set(m.group(0).strip() for m in _WHEN.finditer(blob))),
        "plans_mentioned": sorted(set(m.group(1).title() for m in _PLAN.finditer(blob))),
        "emails_mentioned": sorted(set(_EMAIL.findall(blob))),
    }


def build_handoff(message: str, parts: list[PartResult], principal: Principal, conversation: Conversation,
                  language: str, customer_reply: str, next_steps: list[str], history_turns: int,
                  reason_labels: dict[str, str]) -> Handoff:
    now = datetime.now(timezone.utc)
    ticket = hashlib.sha1(f"{principal.user_id}|{message}|{now.isoformat()}".encode()).hexdigest()[:10].upper()
    escalated = [p for p in parts if p.action == "handover"]
    history = [{"customer": t.user, "assistant": t.reply, "outcome": t.action} for t in conversation.recent(history_turns)]
    collected = collect_facts([t.user for t in conversation.turns] + [message])
    collected["documents_checked"] = sorted({d for p in parts for d in p.retrieved})
    collected["answered_already"] = [{"ask": p.text, "documents": p.doc_ids} for p in parts if p.action == "answer"]
    return Handoff(
        ticket_id=f"LL-{ticket}",
        created_at=now.strftime("%Y-%m-%d %H:%M UTC"),
        priority="urgent" if any(p.urgent for p in parts) else "normal",
        customer_id=principal.user_id,
        original_message=message,
        language=language,
        detected_intents=sorted({p.intent for p in parts}),
        reasons=[reason_labels.get(p.reason or "", p.reason or "") for p in escalated],
        parts=[{"ask": p.text, "outcome": p.action, "intent": p.intent, "reason": p.reason,
                "confidence": p.confidence, "decided_by": p.decided_by, "note": p.summary} for p in parts],
        collected=collected,
        conversation=history,
        suggested_next_step=" ".join(s for s in next_steps if s) or "Read the conversation and reply to the customer.",
        customer_was_told=customer_reply,
    )
