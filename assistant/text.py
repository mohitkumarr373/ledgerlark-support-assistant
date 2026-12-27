from __future__ import annotations

import re
import unicodedata

STOPWORDS = set(
    """
    a an the and or but if of to in on at for from by with about as into is are was were be
    been being do does did doing have has had having i me my we our us you your it its this
    that these those he she they them their there here what which who whom whose when where
    why how can could would should will shall may might must not no yes so than then too very
    just also only own same other some any each all both few more most such up down out over
    under again further once ok okay please hi hello thanks thank im ive dont cant still now off
    get got go one way there's
    """.split()
)

GENERIC_WORDS = set(
    """
    work working works worked change changing changed fix fixing broken issue issues problem
    problems thing things stuff need needs want wants make use using do help happen happening
    happened going wrong error doesnt isnt wont something anything everything again
    """.split()
)

HINGLISH_WORDS = set(
    """
    kaise karu karun karoon kare karna karein ke liye ka ki hai hain kya mera meri mere mujhe
    nahi nahin band ek bhool gaya gayi kar chahiye aur se ko mein hum aap kyun kab kitna
    kitne raha rahi wala wali abhi bhi toh aayega aayegi aaega aaegi milega milegi hoga hogi jayega
    jaayega sakta sakte sakti batao bataiye kaun kahan kaunsa kaunsi din ghante ghanta mahine mahina
    saal hafte hafta baar waqt der
    """.split()
)

HINGLISH_MEANING = {
    "kaise": "how", "kitne": "how many", "kitna": "how much", "kitni": "how many", "kab": "when", "kahan": "where",
    "din": "days", "ghante": "hours", "ghanta": "hour", "mahine": "month", "mahina": "month", "saal": "year",
    "hafte": "week", "band": "stop", "bhool": "forgot", "naya": "new", "nayi": "new", "banaun": "create",
    "banana": "create", "banaye": "create", "bhej": "send", "bhejna": "send", "bhejun": "send", "jodun": "add",
    "jodna": "add", "joden": "add", "dun": "give", "dena": "give", "dein": "give", "chalta": "lasts",
    "chalti": "lasts", "aayega": "arrive", "aayegi": "arrive", "milega": "get", "milegi": "get", "hatana": "remove", "aaya": "arrived", "aayi": "arrived", "nahi": "not", "nahin": "not", "badal": "changed",
    "badle": "changed", "diye": "", "kisi": "someone", "abhi": "yet", "tak": "",
    "hatao": "remove", "badlun": "change", "badalna": "change", "sakte": "can", "sakta": "can",
}


def to_english(text: str) -> str:
    return re.sub(r"[A-Za-z]+", lambda m: HINGLISH_MEANING.get(m.group(0).lower(), m.group(0)), text)


PHRASES: list[tuple[str, str]] = [
    (r"\blog ?in\b|\bsign ?in\b|\blogin\b", " user "),
    (r"\bby itself\b|\bautomatically\b|\bon (its|their) own\b", " recurring "),
    (r"\bmoney back\b", " refund "),
    (r"\blocked out\b", " locked "),
    (r"\bin one go\b|\bat a time\b|\bat once\b", " at once "),
    (r"\bpeople\b|\bsomeone\b|\bteammates?\b|\bstaff members?\b|\bemployees?\b", " user "),
    (r"\bbhool\b", " forgot "),
    (r"\bband\b", " stop "),
]

SYNONYMS = {
    "gst": "tax",
    "vat": "tax",
    "client": "customer",
    "login": "user",
    "seat": "user",
    "member": "user",
    "pay": "pay",
    "payout": "payout",
    "bank": "bank",
    "cap": "limit",
    "delay": "late",
}


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", text).strip().lower()


def stem(word: str) -> str:
    w = word
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 5 and w.endswith("ing"):
        return w[:-3]
    if len(w) > 4 and w.endswith("ed"):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def raw_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9][a-z0-9,']*[a-z0-9]|[a-z0-9]", normalise(text))


def tokens(text: str, drop_stopwords: bool = True) -> list[str]:
    t = normalise(text)
    for pattern, replacement in PHRASES:
        t = re.sub(pattern, replacement, t)
    out = []
    for w in re.findall(r"[a-z0-9]+", t.replace("'", "")):
        if drop_stopwords and w in STOPWORDS:
            continue
        s = stem(w)
        out.append(SYNONYMS.get(s, s))
    return out


def content_tokens(text: str) -> list[str]:
    return [t for t in tokens(text) if t not in GENERIC_WORDS and t not in HINGLISH_WORDS]


def detect_language(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    words = set(raw_words(text))
    if len(words & HINGLISH_WORDS) >= 2:
        return "hi-Latn"
    return "en"


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text.strip())
    return [p.strip() for p in parts if p.strip()]


def shingles(text: str, n: int = 6) -> set[tuple[str, ...]]:
    words = re.findall(r"[a-z0-9]+", normalise(text))
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def edit_distance(a: str, b: str, limit: int = 2) -> int:
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev2, prev = None, list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
            if prev2 is not None and i > 1 and j > 1 and ca == b[j - 2] and a[i - 2] == cb:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        if min(cur) > limit:
            return limit + 1
        prev2, prev = prev, cur
    return prev[-1]


def correct_spelling(text: str, vocabulary: set[str], names: set[str] = frozenset(), english: bool = True) -> str:
    from .dictionary import is_word, nearest_word, uses

    vocab = sorted(w for w in vocabulary if w.isalpha() and len(w) >= 3)

    def fix(match: re.Match) -> str:
        word = match.group(0)
        low = word.lower()
        if match.start() > 0 and (word[:1].isupper() or any(c.isupper() for c in word[1:])) and not text[:match.start()].rstrip().endswith((".", "?", "!")):
            if low not in names and not any(edit_distance(low, n, 1) <= 1 for n in names):
                return word
        if len(low) < 5 or low in vocabulary or stem(low) in vocabulary or low in STOPWORDS or low in HINGLISH_WORDS:
            return word
        if is_word(low):
            if uses(low, exact=True) == 0:
                near = [n for n in names if edit_distance(low, n, 1) <= 1]
                if near:
                    return min(near).capitalize() if word[0].isupper() else min(near)
            return word
        limit = 1 if len(low) <= 6 else 2
        best = None
        for w in list(vocab) + sorted(STOPWORDS):
            if w[0] != low[0] and w[:2] != low[1::-1]:
                continue
            d = edit_distance(low, w, limit)
            if d <= limit:
                key = (d, w[0] != low[0], abs(len(w) - len(low)), w)
                best = min(best, key) if best else key
        if best:
            return best[3]
        return (nearest_word(low) if english else "") or word

    return re.sub(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)?", lambda m: m.group(0) if re.search("['\u2019]", m.group(0)) else fix(m), text)


def add_synonyms(text: str, vocabulary: set[str]) -> str:
    from .dictionary import close_synonyms

    known = vocabulary | {stem(w) for w in vocabulary}
    extra = []
    for word in content_tokens_raw(text):
        if word in known or stem(word) in known:
            continue
        extra += [s for s in close_synonyms(word) if s in known or stem(s) in known]
        if len(word) >= 5:
            extra += sorted(w for w in vocabulary if w.isalpha() and w.startswith(word) and 0 < len(w) - len(word) <= 3)
    extra = [w for w in dict.fromkeys(extra) if w not in text.lower()]
    return f"{text} ({' '.join(extra)})" if extra else text


def content_tokens_raw(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]+", normalise(text)) if len(w) >= 3 and w not in STOPWORDS and w not in GENERIC_WORDS]


def question_sentence(text: str) -> str:
    sentences = split_sentences(text)
    asks = [s for s in sentences if s.endswith("?")]
    return asks[-1] if asks else text
