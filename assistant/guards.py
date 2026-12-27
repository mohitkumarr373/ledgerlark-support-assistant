from __future__ import annotations

import re
from dataclasses import dataclass, field

from .ingest import KnowledgeBase
from .text import content_tokens, normalise, raw_words, shingles, split_sentences

LEAK_SHINGLE = 6


@dataclass
class Draft:
    action: str
    reply: str
    doc_ids: list[str] = field(default_factory=list)
    evidence: list = field(default_factory=list)
    intents: list[str] = field(default_factory=list)
    reason: str | None = None
    summary: str = ""
    language: str = ""
    usage: dict = field(default_factory=dict)
    trace: list[str] = field(default_factory=list)


class LeakDetector:
    def __init__(self, kb: KnowledgeBase, extra_terms: list[str]):
        self.kb = kb
        self.extra_terms = extra_terms
        self._cache: dict[str, tuple[set, set]] = {}

    def _for_role(self, role: str):
        if role not in self._cache:
            hidden = [d for d in self.kb.documents.values() if not d.readable_by(role)]
            visible = [d for d in self.kb.documents.values() if d.readable_by(role)]
            visible_words = {w for d in visible for w in raw_words(d.title + " " + d.content)}
            grams = set()
            terms = set(self.extra_terms) if hidden else set()
            for d in hidden:
                grams |= shingles(d.content, LEAK_SHINGLE)
                for m in re.finditer(r"\b(?:Rs\.?\s*|₹|\$)?\d[\d,]*(?:\.\d+)?\b|(?<=[a-z,] )[A-Z][a-z]{3,}\b", d.content):
                    token = m.group(0).strip()
                    words = raw_words(token)
                    if words and not all(w in visible_words for w in words):
                        terms.add(token)
                        terms.update(w for w in words if any(ch.isdigit() for ch in w) and w not in visible_words)
            self._cache[role] = (grams, terms)
        return self._cache[role]

    def find(self, text: str, role: str, said_by_customer: str = "") -> list[str]:
        grams, terms = self._for_role(role)
        low, theirs = normalise(text), normalise(said_by_customer)

        def present(term: str, where: str) -> bool:
            return bool(re.search(r"(?<![\w,])" + re.escape(normalise(term)) + r"(?![\w,])", where))

        found = [f"mentions '{t}'" for t in sorted(terms) if present(t, low) and not present(t, theirs)]
        copied = shingles(text, LEAK_SHINGLE) & grams
        if copied:
            found.append(f"copies {len(copied)} passage(s) from a document this reader can't see")
        return found


def _squash(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", normalise(s)).strip()


def quote_found(quote: str, kb: KnowledgeBase, doc_id: str) -> bool:
    doc = kb.get(doc_id)
    if not doc:
        return False
    q = _squash(quote)
    if not q:
        return False
    from .ingest import document_sentences

    haystacks = [doc.content] + [s for p in document_sentences(doc.content) for s in p]
    return any(q in _squash(h) for h in haystacks)


def unsupported_sentences(reply: str, evidence: list) -> list[str]:
    support = set()
    for e in evidence:
        support |= set(content_tokens(e.quote))
    bad = []
    for s in split_sentences(reply.split("\n\nSource:")[0]):
        words = set(content_tokens(s))
        if len(words) >= 3 and len(words & support) / len(words) < 0.5:
            bad.append(s)
    return bad


def check(draft: Draft, kb: KnowledgeBase, role: str, leaks: LeakDetector, question: str = "") -> list[str]:
    failures: list[str] = []
    if draft.action not in ("answer", "clarify", "handover"):
        failures.append(f"unknown action '{draft.action}'")
    if not draft.reply.strip():
        failures.append("empty reply")

    if draft.action == "answer":
        if not draft.doc_ids:
            failures.append("answer names no document")
        for d in draft.doc_ids:
            if not kb.citable(d, role):
                failures.append(f"cites '{d}', which this reader can't see or which is not current")
        if not draft.evidence:
            failures.append("answer has no supporting quote")
        for e in draft.evidence:
            if not kb.citable(e.doc_id, role):
                failures.append(f"quotes '{e.doc_id}', which this reader can't see or which is not current")
            elif not quote_found(e.quote, kb, e.doc_id):
                failures.append(f"quote not found word for word in '{e.doc_id}'")
        if {e.doc_id for e in draft.evidence} - set(draft.doc_ids):
            failures.append("quotes come from a document the reply does not name")
        unsupported = unsupported_sentences(draft.reply, draft.evidence)
        if unsupported:
            failures.append(f"{len(unsupported)} sentence(s) not supported by the quotes")

    if draft.action == "clarify" and draft.reply.count("?") != 1:
        failures.append("a clarifying reply must ask exactly one question")

    failures += [f"reply {x}" for x in leaks.find(draft.reply, role, question)]
    return failures
