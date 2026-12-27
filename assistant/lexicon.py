from __future__ import annotations

import re

from .text import stem

_COMMON_VERBS = """
be am is are was were been being have has had do does did done get gets got gotten make makes made
can could will would should shall may might must need needs want wants wanted like let lets go goes
went gone come comes came take takes took give gives gave see sees saw seen look looks find finds
found know knows knew think thinks use uses used try tries tried keep keeps kept put puts set sets
say says said tell tells told ask asks asked work works worked seem seems feel help helps show shows
showed start starts started stop stops stopped turn turns happen happens happened mean means
type typed typing wait waits waited waiting leave leaves left lose loses lost hit hits reach reaches
reached allow allows allowed able sure check checks checked fix fixes fixed change changes changed
charge charges charged pick picks picked choose chooses chose write writes wrote writing written
add adds added remove removes removed send sends sent sending receive receives received get got
pay pays paid paying file filed do doing include includes included contain contains last lasts
enter enters entered locate effect effects
""".split()

_GENERIC_NOUNS = """
amount amounts thing things stuff way ways option options detail details information info number
numbers time times day days week weeks month months year years question questions problem problems
issue issues part parts kind kinds sort type types lot lots bit place places side end start case
cases point reason reasons result results example examples person people someone something anything
data request requests format formats
everything nothing one ones another other others same help support team company business account
""".split()

_CHATTER = """
please thanks thank hi hello hey ok okay asap urgent urgently quickly quick fast soon now today
yesterday tomorrow already still again also really very just even ago later earlier last next first
many much more most less few lot lots some any every each all both either neither maybe actually
basically currently right wrong new old little big small whole exactly probably sorry dear sir madam
one two three four five six seven eight nine ten twenty hundred thousand waiting client customer
long often usually normally generally possible okay fine able way
per via myself yourself ourselves valid still true anytime anywhere
""".split()

_FUNCTION_WORDS = """
between without within until unless whenever wherever whatever whichever however whoever together across
around through throughout during before after since while among against toward towards upon onto off away
along beside besides beyond inside outside instead rather whether though although
certain various several different same similar such particular specific exact usual normal total whole
entire maximum minimum max min limit plenty lots
process processing handle handling manage managing deal dealing arrange sort
difference differences compare comparison versus
""".split()

STOP_FOR_COVERAGE = {stem(w) for w in _COMMON_VERBS + _GENERIC_NOUNS + _CHATTER + _FUNCTION_WORDS}


_TRAILING_FOR = re.compile(r"\bfor\s+(?:my |our |a |an |the )?((?:[a-z0-9'-]+\s*){1,3})[?.!]*\s*$", re.I)


def key_terms(text: str) -> list[str]:
    from .text import content_tokens

    words = content_tokens(text)
    trailing = _TRAILING_FOR.search(text.strip())
    if trailing:
        modifier = set(content_tokens(trailing.group(1)))
        if [w for w in words if w not in modifier]:
            words = [w for w in words if w not in modifier]
    out = []
    for t in words:
        if t in STOP_FOR_COVERAGE or t.isdigit() or len(t) < 3:
            continue
        if t not in out:
            out.append(t)
    return out


def term_words(text: str) -> dict[str, str]:
    from .text import raw_words, tokens

    out: dict[str, str] = {}
    for w in raw_words(text):
        t = tokens(w, drop_stopwords=False)
        if len(t) == 1:
            out.setdefault(t[0], w.replace("'", ""))
    return out


_SUFFIXES = ("ations", "ation", "ments", "ment", "ances", "ance", "ences", "ence", "ities", "ity", "ions", "ion",
             "als", "al", "ive", "able", "ible", "ingly", "ing", "edly", "ed", "ers", "er", "ies", "es", "s")


def word_root(word: str) -> str:
    w = word.lower()
    for suffix in _SUFFIXES:
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            w = w[: -len(suffix)]
            break
    return w.rstrip("eyi") if len(w) > 4 else w


def _is_anagram_typo(word: str, common: set[str]) -> bool:
    return any(len(c) == len(word) and c != word and sorted(c) == sorted(word) for c in common)


def uncovered(terms: list[str], present: set[str], vocabulary: set[str],
              typed: dict[str, str] | None = None, text: str = "") -> tuple[list[str], list[str]]:
    import difflib

    from .dictionary import available, close_synonyms, describing_synonyms, is_word
    from .text import STOPWORDS, normalise, tokens

    typed = typed or {}
    common = STOPWORDS | STOP_FOR_COVERAGE
    flat = f" {' '.join(re.findall(r'[a-z0-9]+', normalise(text)))} "
    missing, said_otherwise = [], []
    roots = {word_root(w) for w in present if len(w) >= 5}
    for t in terms:
        if t in present or any(len(t) >= 4 and (w.startswith(t) or t.startswith(w)) and abs(len(w) - len(t)) <= 2
                               for w in present if len(w) >= 4):
            continue
        if any(s in present or stem(s) in present for s in close_synonyms(typed.get(t, t))):
            continue
        if t.endswith(("ten", "en")) and (t[:-3] in present or t[:-2] in present):
            continue
        if len(t) >= 5 and word_root(t) in roots:
            continue
        if t.startswith("un") and len(t) >= 6 and (t[2:] in present or word_root(t[2:]) in roots):
            continue
        word = typed.get(t, t)
        if available() and is_word(word):
            if _is_anagram_typo(word, STOPWORDS):
                continue
            synonyms = describing_synonyms(word)
            if any((f" {s} " in flat) if " " in s else (tokens(s) and tokens(s)[0] in present) for s in synonyms):
                said_otherwise.append(t)
                continue
            missing.append(t)
            continue
        if any(w[:1] == t[:1] and abs(len(w) - len(t)) <= 1
               and difflib.SequenceMatcher(None, t, w).ratio() >= 0.75 for w in present | common):
            continue
        missing.append(t)
    return missing, said_otherwise
