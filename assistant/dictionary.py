from __future__ import annotations

from functools import lru_cache

from .config import REPO_ROOT

PATH = REPO_ROOT / "data" / "lexicon" / "english.tsv"


@lru_cache(maxsize=1)
def _table() -> tuple[dict[str, str], dict[str, list[str]], dict[str, list[str]], dict[str, int]]:
    if not PATH.exists():
        return {}, {}, {}, {}
    pos_of, synonyms, close, uses = {}, {}, {}, {}
    for line in PATH.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            word, pos, syn, near, count = (line.split("\t") + ["", "", "", "0"])[:5]
            pos_of[word] = pos
            uses[word] = int(count or 0)
            if syn:
                synonyms[word] = syn.split(",")
            if near:
                close[word] = near.split(",")
    return pos_of, synonyms, close, uses


def _words() -> dict[str, str]:
    return _table()[0]


def _base_forms(word: str) -> list[str]:
    w = word.lower()
    forms = [w]
    if w.endswith("ies") and len(w) > 4:
        forms.append(w[:-3] + "y")
    if w.endswith("es") and len(w) > 3:
        forms.append(w[:-2])
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        forms.append(w[:-1])
    if w.endswith("ed") and len(w) > 4:
        forms += [w[:-2], w[:-1]]
        if len(w) > 5 and w[-3] == w[-4]:
            forms.append(w[:-3])
    if w.endswith("ing") and len(w) > 5:
        forms += [w[:-3], w[:-3] + "e"]
        if w[-4] == w[-5]:
            forms.append(w[:-4])
    if w.endswith("est") and len(w) > 5:
        forms += [w[:-3], w[:-2]]
    if w.endswith("er") and len(w) > 4:
        forms += [w[:-2], w[:-1]]
    return forms


def available() -> bool:
    return bool(_words())


def part_of_speech(word: str) -> str:
    words = _words()
    for form in _base_forms(word):
        if form in words:
            return words[form]
    return ""


def is_word(word: str) -> bool:
    return bool(part_of_speech(word))


def describing_synonyms(word: str) -> list[str]:
    words, synonyms, _, _ = _table()
    for form in _base_forms(word):
        if form in words:
            return synonyms.get(form, [])
    return []


def close_synonyms(word: str) -> list[str]:
    words, _, close, _ = _table()
    for form in _base_forms(word):
        if form in words:
            return close.get(form, [])
    return []


def uses(word: str, exact: bool = False) -> int:
    counts = _table()[3]
    if exact:
        return counts.get(word.lower(), 0)
    return max((counts.get(f, 0) for f in _base_forms(word) if f in counts), default=0)


@lru_cache(maxsize=1)
def _deletes() -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for word, n in _table()[3].items():
        if len(word) >= 3:
            for key in {word} | {word[:i] + word[i + 1:] for i in range(len(word))}:
                index.setdefault(key, []).append(word)
    return index


def nearest_word(word: str) -> str:
    index = _deletes()
    keys = {word} | {word[:i] + word[i + 1:] for i in range(len(word))}
    found = {w for k in keys for w in index.get(k, [])}
    from .text import edit_distance
    found = [w for w in found if edit_distance(word, w, 1) <= 1 and (w[0] == word[0] or w[:2] == word[1::-1])]
    if not found:
        return ""
    return max(found, key=lambda w: (w[0] == word[0], len(w) == len(word) + 1, uses(w), w))
