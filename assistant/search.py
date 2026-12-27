from __future__ import annotations

import math
from functools import lru_cache
from collections import Counter
from dataclasses import dataclass

from .embeddings import Embedder, HashedNgramEmbedder, cosine
from .ingest import KnowledgeBase
from .schema import Chunk
from .text import content_tokens, tokens


@dataclass
class Hit:
    chunk: Chunk
    score: float
    bm25: float
    vector: float
    coverage: float
    title: str


class BM25:
    def __init__(self, docs: list[tuple[str, list[str]]], k1: float = 1.2, b: float = 0.75):
        self.ids = [d[0] for d in docs]
        self.tf = [Counter(d[1]) for d in docs]
        self.len = [len(d[1]) for d in docs]
        self.avgdl = sum(self.len) / max(1, len(self.len))
        df = Counter(t for _, toks in docs for t in set(toks))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query_tokens: list[str], allowed: set[str]) -> dict[str, float]:
        out = {}
        for cid, tf, dl in zip(self.ids, self.tf, self.len):
            if cid not in allowed:
                continue
            s = 0.0
            for t in query_tokens:
                f = tf.get(t, 0)
                if f:
                    s += self.idf.get(t, 0.0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            if s > 0:
                out[cid] = s
        return out


class HybridSearch:
    def __init__(self, kb: KnowledgeBase, settings: dict, embedder: Embedder | None = None):
        self.kb = kb
        self.cfg = settings
        self.chunks = {c.chunk_id: c for c in kb.chunks}
        self.search_text = {c.chunk_id: f"{kb.get(c.doc_id).title}. {kb.get(c.doc_id).title}. {c.text}" for c in kb.chunks}
        self.bm25 = BM25([(cid, tokens(t)) for cid, t in self.search_text.items()])
        self.embedder = embedder or HashedNgramEmbedder()
        self.embedder.fit(list(self.search_text.values()))
        self.vectors = {cid: self.embedder.embed(t) for cid, t in self.search_text.items()}
        self.doc_tokens = {d.doc_id: set(tokens(d.title + " " + d.content)) for d in kb.documents.values()}
        self.all_tokens = set().union(*self.doc_tokens.values()) if self.doc_tokens else set()

    def allowed_chunks(self, role: str | None) -> set[str]:
        return {c.chunk_id for c in self.kb.chunks
                if self.kb.get(c.doc_id).is_active and (role is None or self.kb.get(c.doc_id).readable_by(role))}

    def search(self, query: str, role: str | None) -> list[Hit]:
        allowed = self.allowed_chunks(role)
        if not allowed:
            return []
        n = self.cfg.get("candidates", 12)
        q_tokens = [t for t in dict.fromkeys(tokens(query)) if not t.isdigit()]
        bm = self.bm25.scores(q_tokens, allowed)
        qv = self.embedder.embed(query)
        vec = {cid: cosine(qv, self.vectors[cid]) for cid in allowed}

        bm_rank = sorted(bm, key=bm.get, reverse=True)[:n]
        vec_rank = sorted((c for c in vec if vec[c] > 0), key=vec.get, reverse=True)[:n]
        k = self.cfg.get("rrf_k", 60)
        fused: Counter = Counter()
        for ranking in (bm_rank, vec_rank):
            for rank, cid in enumerate(ranking):
                fused[cid] += 1.0 / (k + rank + 1)

        topic = {t for t in content_tokens(query) if not t.isdigit()}
        hits = []
        for cid, _ in fused.most_common(n):
            chunk = self.chunks[cid]
            doc_toks = self.doc_tokens[chunk.doc_id]
            known = topic & self.all_tokens
            total = sum(topic_weight(t) for t in known)
            coverage = sum(topic_weight(t) for t in known & doc_toks) / total if known else 0.0
            hits.append(Hit(chunk, 0.0, bm.get(cid, 0.0), vec.get(cid, 0.0), coverage, self.kb.get(chunk.doc_id).title))
        for h in hits:
            h.score = rerank_score(h)
        return sorted(hits, key=lambda h: h.score, reverse=True)

    def confidence(self, hits: list[Hit]) -> float:
        if not hits:
            return 0.0
        top = hits[0]
        runner = next((h for h in hits[1:] if h.chunk.doc_id != top.chunk.doc_id), None)
        margin = (top.score - runner.score) / top.score if runner and top.score > 0 else 1.0
        conf = 0.55 * top.coverage + 0.30 * min(1.0, top.vector / 0.35) + 0.15 * max(0.0, margin)
        return round(min(1.0, conf), 3)


@lru_cache(maxsize=4096)
def topic_weight(token: str) -> float:
    from .dictionary import uses

    return 1.0 / (1.0 + math.log1p(uses(token)))


def rerank_score(h: Hit) -> float:
    return 1.0 * h.coverage + 0.5 * min(1.0, h.bm25 / 8.0) + 0.8 * h.vector
