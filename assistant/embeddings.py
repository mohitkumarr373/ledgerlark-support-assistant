from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from typing import Protocol

from .text import normalise, tokens


class Embedder(Protocol):
    name: str

    def fit(self, texts: list[str]) -> None: ...

    def embed(self, text: str) -> dict[int, float] | list[float]: ...


def cosine(a, b) -> float:
    if isinstance(a, dict):
        if len(a) > len(b):
            a, b = b, a
        return sum(v * b.get(k, 0.0) for k, v in a.items())
    return sum(x * y for x, y in zip(a, b))


class HashedNgramEmbedder:
    name = "hashed-ngrams"

    def __init__(self, dims: int = 2**18, ngram_range: tuple[int, int] = (3, 5)):
        self.dims = dims
        self.ngram_range = ngram_range
        self.idf: dict[int, float] = {}
        self.default_idf = 1.0

    def _features(self, text: str) -> Counter:
        feats: Counter = Counter()
        words = tokens(text)
        for w in words:
            feats[self._hash("w:" + w)] += 2.0
        for w in re.findall(r"[a-z0-9]+", normalise(text)):
            padded = f" {w} "
            lo, hi = self.ngram_range
            for n in range(lo, hi + 1):
                for i in range(len(padded) - n + 1):
                    feats[self._hash("c:" + padded[i : i + n])] += 1.0
        return feats

    def _hash(self, s: str) -> int:
        return int.from_bytes(hashlib.blake2b(s.encode(), digest_size=8).digest(), "little") % self.dims

    def fit(self, texts: list[str]) -> None:
        df: Counter = Counter()
        for t in texts:
            df.update(set(self._features(t)))
        n = max(1, len(texts))
        self.idf = {f: math.log((1 + n) / (1 + c)) + 1.0 for f, c in df.items()}
        self.default_idf = math.log(1 + n) + 1.0

    def embed(self, text: str) -> dict[int, float]:
        feats = self._features(text)
        vec = {f: (1 + math.log(c)) * self.idf.get(f, self.default_idf) for f, c in feats.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {f: v / norm for f, v in vec.items()}


class SentenceTransformerEmbedder:
    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        from sentence_transformers import SentenceTransformer

        self.name = model_name
        self.model = SentenceTransformer(model_name)

    def fit(self, texts: list[str]) -> None:
        pass

    def embed(self, text: str) -> list[float]:
        return list(self.model.encode(text, normalize_embeddings=True))
