from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field

from .text import content_tokens, split_sentences

_JOINERS = re.compile(
    r"(?:,\s*|\s+)(?:and\s+)?(?:also[,]?\s+)(?=(?:can|could|how|what|which|why|when|where|who|is|are|do|does|will|would|should|please)\b)"
    r"|,\s*and\s+(?=(?:can|could|how|what|which|why|when|where|who|is|are|do|does|will|would|should)\b)",
    re.I,
)


def split_asks(message: str) -> list[str]:
    sentences = split_sentences(message.strip())
    pieces: list[str] = []
    for s in sentences:
        parts = [p.strip(" ,") for p in _JOINERS.split(s) if p and p.strip(" ,")]
        pieces.extend(parts if len(parts) > 1 else [s])

    asks: list[str] = []
    context: list[str] = []
    for p in pieces:
        is_question = p.endswith("?") or re.match(r"(?i)^(please|can|could|how|what|which|why|when|where|who|is|are|do|does|will|would|should)\b", p)
        if is_question:
            asks.append(" ".join(context + [p]))
            context = []
        else:
            context.append(p)
    if context:
        if asks:
            asks[-1] = asks[-1] + " " + " ".join(context)
        else:
            asks.append(" ".join(context))
    if len(asks) > 1 and any(not content_tokens(a) for a in asks):
        return [message.strip()]
    return asks or [message.strip()]


@dataclass
class Turn:
    user: str
    query: str
    action: str
    reply: str
    doc_ids: list[str]


@dataclass
class Conversation:
    conversation_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    turns: list[Turn] = field(default_factory=list)

    def recent(self, n: int) -> list[Turn]:
        return self.turns[-n:]


_FOLLOW_UP = re.compile(
    r"(?i)^\s*(and|also|what about|how about|and if|what if|but|then|ok(ay)?|so)\b|\b(it|that|this|they|them|those|there)\b"
)


def needs_context(text: str) -> bool:
    return len(content_tokens(text)) <= 4 and bool(_FOLLOW_UP.search(text))


def contextualise(message: str, conversation: Conversation) -> tuple[str, str]:
    if not conversation.turns:
        return message, "new"
    last = conversation.turns[-1]
    if last.action == "clarify":
        return f"{last.user} {message}", "answer to a clarifying question"
    if needs_context(message):
        return f"{last.query} {message}", "follow-up"
    return message, "new"
