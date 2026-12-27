from __future__ import annotations

import re

GREETING = r"(hi+|hey+|hello+|helo|hiya|yo|namaste|namaskar|good (morning|afternoon|evening|day))"
NAME = r"( there| team| ledgerlark| bot| assistant| claude| support)?"
POLITE = r"( please| pls| plz| again| so much| a lot| very much| a ton)*"

KINDS = [
    ("capabilities", r"(what|which) (all )?(things |topics )?(can|do|could) (you|u) (help|assist)( me| us)?( with)?|"
                     r"how (can|could|do) (you|u) help( me| us)?|what (can|do|could) (you|u) do( for (me|us))?|"
                     r"what (are|is) (you|u) (for|able to do)|what (do )?(you|u) (know|cover)|"
                     r"(aap|tum) kya kar (sakte|sakti) (ho|hain)|kis (cheez|cheezon|baat) mein madad kar (sakte|sakti) (ho|hain)"),
    ("identity", r"who (are|r) (you|u)|what (are|r) (you|u)|who (am i|is this) (talking|speaking|chatting) (to|with)|"
                 r"are (you|u) (a )?(bot|robot|human|person|real|ai|real person)|what is this|(aap|tum) kaun (ho|hain)"),
    ("roles", r"(who|what) (is|are) (a |an |the )?(support agents?|agents?|customers?|managers?|staff)( here| on this page| in this demo)?|"
              r"(i mean )?what (is|does) (the )?(meaning of )?(signed in as |sign in as )?(a |the )?(support agent|customer|manager)( mean)?( here)?|"
              r"(i mean )?what is the meaning of (a |the )?(support agent|customer|manager)( here)?|"
              r"who am i signed in as|what roles? (are there|can i (sign in|log in) as)|(what|which) (are the )?roles"),
    ("thanks", r"(ok(ay)? |great |perfect |cool |awesome )?(thanks|thank (you|u)|thx|ty|cheers|thankyou|shukriya|dhanyavad|dhanyawad)"
               r"( for (the|your) help)?"),
    ("goodbye", r"(ok(ay)? )?(bye|goodbye|good bye|see (you|ya)|that'?s all|nothing else|no(pe)?,? (that'?s|thats) (all|it)|alvida)"),
]


def _clean(text: str) -> str:
    text = text.lower().replace("\u2019", "'")
    text = re.sub(r"[^\w\s']", " ", text)
    return " ".join(text.split())


def small_talk_kind(text: str) -> str | None:
    t = _clean(text)
    if not t:
        return None
    rest = re.sub(rf"^{GREETING}{NAME}\s*", "", t).strip()
    if not rest:
        return "greeting"
    for kind, pattern in KINDS:
        if re.fullmatch(rf"({pattern}){POLITE}", rest):
            return kind
    return None


def help_topics(kb, role: str) -> list[str]:
    return [d.title for d in sorted(kb.documents.values(), key=lambda d: d.doc_id) if kb.citable(d.doc_id, role)]


INTRO = {
    "en": "I'm Ledgerlark's support assistant. I answer from Ledgerlark's help articles and tell you which one each answer comes from.",
    "hi-Latn": "Main Ledgerlark ka support assistant hoon. Main Ledgerlark ke help articles se jawab deta hoon aur batata hoon ki jawab kis article se hai.",
}
LIST_LEAD = {"en": "I can help with:", "hi-Latn": "Main in cheezon mein madad kar sakta hoon:"}
PERSON = {
    "en": "For anything about your own account or payments, or something that looks wrong, I'll pass you to a person on the support team.",
    "hi-Latn": "Aapke apne account ya payments ki baat ho, ya kuch galat lage, toh main aapko support team ke ek vyakti tak pahuncha dunga.",
}
GREET = {"en": "Hi! What can I help you with today?", "hi-Latn": "Namaste! Aaj main aapki kya madad kar sakta hoon?"}
ASK_MORE = {"en": "What do you need?", "hi-Latn": "Aapko kya chahiye?"}
THANKS = {"en": "You're welcome! Is there anything else I can help with?", "hi-Latn": "Koi baat nahi! Kya main aur kisi cheez mein madad kar sakta hoon?"}
BYE = {"en": "Thanks for getting in touch. Have a good day!", "hi-Latn": "Sampark karne ke liye dhanyavad. Aapka din achha rahe!"}


ROLES = {
    "en": ("This assistant has two kinds of reader. A customer sees the public help articles, and anything about "
           "their own account goes to a person. A support agent is Ledgerlark staff: they also see the staff-only "
           "articles, and the full ticket and decision for each handover."),
    "hi-Latn": ("Is assistant ke do tarah ke reader hain. Customer sirf public help articles dekhta hai, aur apne account "
                "ki baat ek vyakti ko jaati hai. Support agent Ledgerlark ka staff hai: woh staff-only articles bhi dekhta "
                "hai, aur har handover ka poora ticket."),
}
NOW = {
    "en": {"customer": "You're signed in as a customer.", "support": "You're signed in as a support agent.",
           "manager": "You're signed in as a manager, which sees the same as a support agent."},
    "hi-Latn": {"customer": "Aap customer ke roop mein signed in hain.", "support": "Aap support agent ke roop mein signed in hain.",
                "manager": "Aap manager ke roop mein signed in hain."},
}


def small_talk_reply(kind: str, topics: list[str], language: str, role: str = "customer") -> str:
    lang = language if language in INTRO else "en"
    if kind == "roles":
        return f"{ROLES[lang]} {NOW[lang].get(role, '')}".strip()
    listing = LIST_LEAD[lang] + "\n" + "\n".join(f"- {t}" for t in topics)
    if kind == "greeting":
        return f"{GREET[lang]} {INTRO[lang]}"
    if kind == "identity":
        return f"{INTRO[lang]} {PERSON[lang]} {ASK_MORE[lang]}"
    if kind == "capabilities":
        return f"{INTRO[lang]}\n\n{listing}\n\n{PERSON[lang]}"
    if kind == "thanks":
        return THANKS[lang]
    return BYE[lang]
