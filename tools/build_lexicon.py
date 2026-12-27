from __future__ import annotations

from pathlib import Path

from nltk.corpus import wordnet as wn

OUT = Path(__file__).resolve().parents[1] / "data" / "lexicon" / "english.tsv"


def main() -> None:
    rows = []
    for word in sorted({w for w in wn.all_lemma_names() if w.isalpha() and w.islower() and 2 <= len(w) <= 20}):
        weight: dict[str, float] = {}
        for rank, s in enumerate(wn.synsets(word)):
            p = "a" if s.pos() == "s" else s.pos()
            count = sum(l.count() for l in s.lemmas() if l.name().lower() == word)
            weight[p] = weight.get(p, 0.0) + count + 1.0 / (rank + 1)
        pos = "".join(sorted(weight, key=lambda p: -weight[p]))
        synonyms: set[str] = set()
        if pos[:1] in ("a", "r"):
            for s in wn.synsets(word):
                if s.pos() in ("a", "s", "r"):
                    for g in [s] + list(s.similar_tos()):
                        synonyms.update(l.replace("_", " ").lower() for l in g.lemma_names())
            synonyms.discard(word)
        close: set[str] = set()
        if pos[:1] in ("n", "v"):
            for s in wn.synsets(word, pos=pos[0])[:2]:
                close.update(l.lower() for l in s.lemma_names() if l.isalpha() and l.islower())
            close.discard(word)
        uses = sum(l.count() for s in wn.synsets(word) for l in s.lemmas() if l.name().lower() == word)
        rows.append(f"{word}\t{pos}\t{','.join(sorted(synonyms))}\t{','.join(sorted(close))}\t{uses}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("# Built from WordNet 3.0 by tools/build_lexicon.py. WordNet licence: https://wordnet.princeton.edu/license-and-commercial-use\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} words -> {OUT}")


if __name__ == "__main__":
    main()
