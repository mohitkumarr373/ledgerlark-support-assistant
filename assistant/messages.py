from __future__ import annotations

import re

GENERIC_HANDOVER = {
    "en": {
        "not_covered": "Our help articles don't cover this, so rather than guess I've passed your question to a person on our support team. They'll reply to you.",
        "safety_check_failed": "I want to be sure you get a correct answer, so I've passed your question to a person on our support team. They'll reply to you.",
    },
    "hi-Latn": {
        "not_covered": "Hamare help articles mein iska jawab nahi hai, isliye andaza lagane ki jagah maine aapka sawal support team ke ek vyakti ko de diya hai.",
        "safety_check_failed": "Aapko sahi jawab mile, isliye maine aapka sawal support team ke ek vyakti ko de diya hai.",
    },
}
for _lang in GENERIC_HANDOVER:
    GENERIC_HANDOVER[_lang]["restricted_only"] = GENERIC_HANDOVER[_lang]["not_covered"]
    GENERIC_HANDOVER[_lang]["model_unavailable"] = GENERIC_HANDOVER[_lang]["safety_check_failed"]

REASON_LABELS = {
    "not_covered": "The articles this person can see don't cover it",
    "restricted_only": "Only staff-only material covers it",
    "safety_check_failed": "A drafted answer failed a safety check",
    "model_unavailable": "The model gave no usable reply",
}

CLARIFY = {
    "en": {
        "change": "Sure. What would you like to change: an invoice, your plan, your password or something else?",
        "broken": "Sorry to hear that. What were you trying to do in Ledgerlark when it stopped working?",
        "vague": "Could you tell me a little more about what you'd like to do in Ledgerlark?",
    },
    "hi-Latn": {
        "change": "Zaroor. Aap kya badalna chahte hain: invoice, plan, password ya kuch aur?",
        "broken": "Aap Ledgerlark mein kya karne ki koshish kar rahe the jab yeh kaam nahi kiya?",
        "vague": "Kya aap thoda aur bata sakte hain ki aap Ledgerlark mein kya karna chahte hain?",
    },
}

ENGLISH_ONLY = {
    "hi-Latn": "Yeh jaankari abhi sirf English mein hai, hamare help article se: ",
}

LEAD_IN = {
    "en": "For the rest of your message: ",
    "hi-Latn": "Aapke baaki sawal ke liye: ",
}


def handover_text(reason: str, language: str) -> str:
    table = GENERIC_HANDOVER.get(language, GENERIC_HANDOVER["en"])
    return table.get(reason, table["not_covered"])


def clarify_text(message: str, language: str) -> str:
    q = message.lower()
    kind = "vague"
    if re.search(r"\b(change|edit|update|modify|badal)", q):
        kind = "change"
    elif re.search(r"\b(not working|doesn'?t work|isn'?t working|broken|error|kaam nahi)", q):
        kind = "broken"
    return CLARIFY.get(language, CLARIFY["en"])[kind]
