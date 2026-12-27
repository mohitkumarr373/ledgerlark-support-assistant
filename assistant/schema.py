from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date


@dataclass
class Document:
    doc_id: str
    title: str
    content: str
    audience: str
    access_roles: list[str]
    updated_at: date
    version: int = 1
    status: str = "active"
    superseded_by: str | None = None
    department: str = ""
    source_path: str = ""
    flags: list[str] = field(default_factory=list)

    def readable_by(self, role: str) -> bool:
        return role in self.access_roles

    @property
    def is_active(self) -> bool:
        return self.status == "active"


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    text: str
    sentences: list[str]


@dataclass(frozen=True)
class Principal:
    user_id: str
    role: str


@dataclass
class Evidence:
    doc_id: str
    quote: str


@dataclass
class PartResult:
    text: str
    action: str
    reply: str
    doc_ids: list[str] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)
    intent: str = "question"
    reason: str | None = None
    urgent: bool = False
    next_step: str = ""
    summary: str = ""
    confidence: float | None = None
    retrieved: list[str] = field(default_factory=list)
    decided_by: str = ""
    trace: list[str] = field(default_factory=list)
    usage: dict = field(default_factory=dict)


@dataclass
class Handoff:
    ticket_id: str
    created_at: str
    priority: str
    customer_id: str
    original_message: str
    language: str
    detected_intents: list[str]
    reasons: list[str]
    parts: list[dict]
    collected: dict
    conversation: list[dict]
    suggested_next_step: str
    customer_was_told: str


@dataclass
class Response:
    action: str
    reply: str
    parts: list[PartResult]
    language: str = "en"
    handoff: Handoff | None = None
    conversation_id: str = ""
    latency_ms: float = 0.0

    @property
    def doc_ids(self) -> list[str]:
        return list(dict.fromkeys(d for p in self.parts for d in p.doc_ids))

    @property
    def retrieved(self) -> list[str]:
        return list(dict.fromkeys(d for p in self.parts for d in p.retrieved))

    @property
    def urgent(self) -> bool:
        return any(p.urgent for p in self.parts)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["doc_ids"] = self.doc_ids
        return d

    def for_customer(self) -> dict:
        return {
            "action": self.action,
            "reply": self.reply,
            "doc_ids": self.doc_ids,
            "language": self.language,
            "conversation_id": self.conversation_id,
            "ticket_id": self.handoff.ticket_id if self.handoff else None,
            "latency_ms": self.latency_ms,
        }
