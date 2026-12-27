from __future__ import annotations

import re

from ..guards import Draft
from ..schema import Evidence
from ..search import Hit
from ..text import content_tokens, tokens

NUMBER_QUESTION = re.compile(r"\b(how (many|much|long|soon|often)|when|what time|limit|maximum|max|minimum|at once|together|lots|bulk|batch|several|in one go)\b", re.I)
STEPS_QUESTION = re.compile(r"\b(how (do|can|to|would)|where|set up|steps?|start|turn (on|off)|switch (on|off)|stop)\b", re.I)
INSTRUCTION = re.compile(r"^(go to|open|choose|pick|tick|add|switch|select|click)\b", re.I)
SECOND_DOC_RATIO = 0.85
MAX_SENTENCES = 4


class OfflineEngine:
    name = "offline"

    def __init__(self, kb):
        self.kb = kb

    def draft(self, ask: str, query: str, hits: list[Hit], role: str, language: str,
              history=None, feedback: str | None = None, hint: str | None = None) -> Draft:
        best = hits[0]
        chosen = [best]
        topic = set(content_tokens(query))
        best_doc_tokens = set(tokens(best.title + " " + best.chunk.text))
        for h in hits[1:]:
            if h.chunk.doc_id == best.chunk.doc_id:
                continue
            adds = (topic & set(tokens(h.title + " " + h.chunk.text))) - best_doc_tokens
            if h.score >= SECOND_DOC_RATIO * best.score and adds:
                chosen.append(h)
            break

        q = set(tokens(query))
        wants_number = bool(NUMBER_QUESTION.search(query))
        wants_steps = bool(STEPS_QUESTION.search(query))
        evidence = []
        for h in chosen:
            scored = []
            for i, s in enumerate(h.chunk.sentences):
                overlap = len(set(tokens(s)) & q)
                if not overlap:
                    continue
                score = overlap
                score += 0.5 * (wants_number and bool(re.search(r"\d|no limit", s, re.I)))
                score += 0.5 * (wants_steps and bool(INSTRUCTION.match(s)))
                scored.append((score, i, s))
            for i, s in enumerate(h.chunk.sentences):
                parent = next((x for x in scored if x[1] == i - 1), None)
                follows = INSTRUCTION.match(s) or (wants_number and re.search(r"\d", s))
                if parent and follows and not any(x[1] == i for x in scored):
                    scored.append((parent[0] - 0.01, i, s))
            top = sorted(scored, key=lambda x: (-x[0], x[1]))[:MAX_SENTENCES]
            evidence += [Evidence(h.chunk.doc_id, s) for _, _, s in sorted(top, key=lambda x: x[1])]
        if not evidence:
            return Draft("handover", "", reason="not_covered", trace=["offline: no sentence in the best document matches"])
        doc_ids = list(dict.fromkeys(e.doc_id for e in evidence))
        sources = "; ".join(self.kb.get(d).title for d in doc_ids)
        reply = " ".join(e.quote for e in evidence) + f"\n\nSource: {sources}"
        return Draft("answer", reply, doc_ids, evidence, intents=["question"], language="en",
                     trace=[f"offline: quoted {len(evidence)} sentence(s) from {', '.join(doc_ids)}"])
