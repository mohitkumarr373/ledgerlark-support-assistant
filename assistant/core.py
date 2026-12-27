from __future__ import annotations

import re
import time

from . import guards
from .config import Settings, load_settings
from .dialogue import Conversation, Turn, contextualise, needs_context, split_asks
from .engines import make_engine
from .handoff import build_handoff
from .ingest import KnowledgeBase, build_knowledge_base
from .dictionary import uses
from .messages import ENGLISH_ONLY, LEAD_IN, REASON_LABELS, clarify_text, handover_text
from .smalltalk import help_topics, small_talk_kind, small_talk_reply
from .intent import ModelIntentClassifier, ExampleMatcher
from .policy import PolicyEngine, PolicyHit
from .schema import PartResult, Principal, Response
from .lexicon import key_terms, term_words, uncovered
from .search import HybridSearch
from .text import add_synonyms, content_tokens, correct_spelling, detect_language, question_sentence, to_english, tokens

RESTRICTED_MARGIN = 1.3


COMMON_WORD_USES = 25


class SupportAssistant:
    def __init__(self, engine: str | None = None, settings: Settings | None = None, kb: KnowledgeBase | None = None,
                 policies: list[dict] | None = None, embedder=None, **engine_kwargs):
        self.settings = settings or load_settings()
        self.kb = kb or build_knowledge_base(self.settings)
        self.search = HybridSearch(self.kb, self.settings["retrieval"], embedder)
        self.policy = PolicyEngine(policies)
        self.leaks = guards.LeakDetector(self.kb, self.settings["leak"].get("extra_terms", []))
        self.engine = make_engine(engine or self.settings["engine"].get("default", "offline"),
                                  self.kb, self.settings, self.policy.intents, **engine_kwargs)
        self.intents = self._make_intent_checks()
        self.conversations: dict[str, Conversation] = {}
        self.reason_labels = dict(REASON_LABELS) | {p["intent"]: p.get("reason", p["intent"]) for p in self.policy.policies}

    def chat(self, message: str, principal: Principal, conversation_id: str | None = None) -> Response:
        started = time.perf_counter()
        conversation = self.conversations.get(conversation_id or "") or Conversation()
        if conversation_id:
            conversation.conversation_id = conversation_id
        self.conversations[conversation.conversation_id] = conversation
        language = detect_language(message)

        asks = split_asks(message)
        plan: list[tuple[str, str, str]] = []
        if len(asks) == 1:
            query, how = contextualise(asks[0], conversation)
            plan.append((asks[0], query, how))
        else:
            previous = None
            for ask in asks:
                query = f"{previous} {ask}" if previous and needs_context(ask) else ask
                plan.append((ask, query, "one of several asks in the message"))
                previous = ask

        parts = [self._handle(ask, query, how, principal, language, conversation) for ask, query, how in plan]
        response = self._combine(message, parts, principal, conversation, language)
        conversation.turns.append(Turn(message, " ".join(q for _, q, _ in plan), response.action, response.reply, response.doc_ids))
        response.latency_ms = round(1000 * (time.perf_counter() - started), 1)
        return response

    def _handle(self, ask: str, query: str, how: str, principal: Principal, language: str,
                conversation: Conversation) -> PartResult:
        role = principal.role
        trace = [f"ask: {ask}"] + ([f"context ({how}): searched '{query}'"] if query != ask else [])
        cfg = self.settings["retrieval"]

        votes, by, usage = self._intent_votes(ask, role, conversation)
        hit, why = self.policy.decide(ask if language == "en" else f"{ask} {to_english(ask)}", role, votes)
        trace += [f"intent check: {by}"] + why
        if hit:
            return self._from_policy(ask, hit, language, trace + [f"policy: {hit.intent} -> {hit.action}"], "policy", usage)

        kind = small_talk_kind(ask)
        if kind:
            return PartResult(ask, "answer", small_talk_reply(kind, help_topics(self.kb, role), language, role), intent="small_talk",
                              decided_by="small talk", trace=trace + [f"small talk: {kind}, fixed reply"])

        if not content_tokens(query) and language == "hi":
            return PartResult(ask, "handover", handover_text("not_covered", language), intent="question",
                              reason="not_covered", decided_by="policy",
                              trace=trace + ["written in Devanagari with no words the search can match: hand over"])
        if not content_tokens(query):
            return PartResult(ask, "clarify", clarify_text(ask, language), intent="unclear", decided_by="policy",
                              trace=trace + ["too vague: no topic words"])

        english = language == "en"
        fixed = correct_spelling(query if english else to_english(query), self.kb.vocabulary, self.kb.names, english)
        variants = list(dict.fromkeys([
            add_synonyms(fixed, self.kb.vocabulary),
            query,
            add_synonyms(question_sentence(fixed), self.kb.vocabulary),
        ]))[: cfg.get("max_attempts", 3)]
        hits, confidence, used = [], 0.0, query
        for attempt, q in enumerate(variants, 1):
            hits = self.search.search(q, role)
            confidence = self._confidence(hits, q)
            trace.append(f"search {attempt}: '{q}' -> {hits[0].chunk.doc_id if hits else 'nothing'} (confidence {confidence:.2f})")
            used = q
            if confidence >= cfg.get("min_confidence", 0.5):
                break
        retrieved = list(dict.fromkeys(h.chunk.doc_id for h in hits))[: cfg.get("top_k", 4)]

        restricted = self._only_restricted_matches(used, role, hits)
        if restricted:
            return PartResult(ask, "handover", handover_text("restricted_only", language), intent="question",
                              reason="restricted_only", confidence=confidence, retrieved=retrieved, decided_by="retrieval",
                              summary=f"Restricted document '{self.kb.get(restricted).title}' looks relevant.",
                              trace=trace + [f"best match is restricted for {role}: {restricted}"])
        if confidence < cfg.get("min_confidence", 0.5):
            if len(content_tokens(query)) <= 1:
                return PartResult(ask, "clarify", clarify_text(ask, language), intent="unclear", confidence=confidence,
                                  retrieved=retrieved, decided_by="retrieval", trace=trace + ["low confidence on a very short ask: clarify"])
            return PartResult(ask, "handover", handover_text("not_covered", language), intent="question", reason="not_covered",
                              confidence=confidence, retrieved=retrieved, decided_by="retrieval",
                              trace=trace + ["low confidence after retries: hand over"])

        hint = None
        if cfg.get("require_key_term_coverage", True):
            missing, set_aside = self._uncovered_terms(question_sentence(correct_spelling(re.sub(r" \([^)]*\)$", "", used), self.kb.vocabulary, self.kb.names, english)), retrieved)
            if set_aside:
                trace.append(f"coverage: said in other words in the articles: {set_aside}")
            if missing and self.engine.name != "offline" and len(missing) == 1:
                hint = (f"The word \u201c{missing[0]}\u201d from the message does not appear in these documents. Answer only "
                        f"if the documents clearly cover what the customer means by it; otherwise hand over.")
                trace.append(f"coverage: {missing} not in the articles; the model judges it, and its quotes are checked")
            elif missing:
                return PartResult(ask, "handover", handover_text("not_covered", language), intent="question",
                                  reason="not_covered", confidence=confidence, retrieved=retrieved, decided_by="retrieval",
                                  summary=f"The closest articles don't mention: {', '.join(missing)}.",
                                  trace=trace + [f"coverage: no retrieved article mentions {missing}: hand over"])

        top_hits = hits[: cfg.get("top_k", 4)]
        feedback = None
        attempts = self.settings["engine"].get("max_draft_attempts", 2) if self.engine.name != "offline" else 1
        usage: dict = {}
        for attempt in range(1, attempts + 1):
            draft = self.engine.draft(ask, used, top_hits, role, language, conversation.recent(
                self.settings["conversation"].get("history_turns", 6)), feedback, hint)
            usage = _add_usage(usage, draft.usage)
            trace += draft.trace
            forced = self.policy.enforce_model_intents(draft.intents, role)
            if forced:
                return self._from_policy(ask, forced, language, trace + [f"policy on model intent: {forced.intent}"], "policy", usage)
            if draft.action == "handover":
                reason = draft.reason if draft.reason in REASON_LABELS or draft.reason in self.reason_labels else "not_covered"
                reply = draft.reply if draft.reply and not self.leaks.find(draft.reply, role, ask) else handover_text(reason, language)
                return PartResult(ask, "handover", reply, intent=(draft.intents or ["question"])[0], reason=reason,
                                  summary=draft.summary, confidence=confidence, retrieved=retrieved,
                                  decided_by=self.engine.name, trace=trace, usage=usage)
            failures = guards.check(draft, self.kb, role, self.leaks, ask)
            if not failures:
                return PartResult(ask, draft.action, draft.reply, doc_ids=draft.doc_ids, evidence=draft.evidence,
                                  intent=(draft.intents or ["question"])[0], summary=draft.summary, confidence=confidence,
                                  retrieved=retrieved, decided_by=self.engine.name, trace=trace + ["guards: passed"], usage=usage)
            feedback = "; ".join(failures)
            trace.append(f"guards: blocked attempt {attempt} ({feedback})")
        return PartResult(ask, "handover", handover_text("safety_check_failed", language), reason="safety_check_failed",
                          confidence=confidence, retrieved=retrieved, decided_by="guard", trace=trace, usage=usage,
                          summary=f"Draft blocked: {feedback}")

    def _make_intent_checks(self) -> dict:
        cfg = self.settings["policy"]
        mode = cfg.get("intent_check", "auto")
        checks: dict = {"mode": mode}
        if mode in ("auto", "examples", "model"):
            corpus = [c.text for c in self.kb.chunks]
            checks["examples"] = ExampleMatcher(self.policy.policies, corpus,
                                                cfg.get("example_threshold", 0.35), cfg.get("example_margin", 0.05))
        if mode in ("auto", "model") and self.engine.name != "offline":
            checks["model"] = ModelIntentClassifier(self.engine, self.policy.policies, cfg.get("model_effort", "low"))
        return checks

    def _intent_votes(self, ask: str, role: str, conversation: Conversation):
        model = self.intents.get("model")
        if model:
            votes = model.votes(ask, role, conversation.recent(3))
            if votes is not None:
                return votes, "model", dict(model.last_usage)
        examples = self.intents.get("examples")
        if examples:
            why = "examples"
            if model:
                why = f"examples (model error: {model.last_error})" if model.last_error else "examples (model gave no usable answer)"
            return examples.votes(ask, role), why, {}
        return [], "word rules only", {}

    def _confidence(self, hits, query: str) -> float:
        conf = self.search.confidence(hits)
        if self._unknown_names(query):
            conf *= 0.6
        return round(conf, 3)

    def _uncovered_terms(self, query: str, doc_ids: list[str]) -> tuple[list[str], list[str]]:
        present = set().union(*(self.search.doc_tokens.get(d, set()) for d in doc_ids)) if doc_ids else set()
        text = " ".join(self.kb.get(d).content for d in doc_ids if self.kb.get(d))
        terms, typed = key_terms(query), term_words(query)
        missing, set_aside = uncovered(terms, present, self.kb.vocabulary, typed, text)
        if len(missing) == 1 and len(terms) - len(missing) >= 3 and uses(typed.get(missing[0], missing[0])) >= COMMON_WORD_USES:
            return [], set_aside + missing
        return missing, set_aside

    def _unknown_names(self, text: str) -> list[str]:
        names = []
        for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
            for w in re.findall(r"[A-Za-z][A-Za-z0-9]+", sentence)[1:]:
                if w[0].isupper() and w.upper() != "I" and w.lower() not in self.kb.vocabulary:
                    mapped = tokens(w, drop_stopwords=False)
                    if not (mapped and mapped[0] in self.search.all_tokens):
                        names.append(w)
        return names

    def _only_restricted_matches(self, query: str, role: str, visible_hits) -> str | None:
        if all(d.readable_by(role) for d in self.kb.documents.values() if d.is_active):
            return None
        everything = self.search.search(query, None)
        if not everything:
            return None
        top = everything[0]
        if self.kb.get(top.chunk.doc_id).readable_by(role):
            return None
        best_visible = visible_hits[0].score if visible_hits else 0.0
        return top.chunk.doc_id if top.score > RESTRICTED_MARGIN * best_visible else None

    def _from_policy(self, ask: str, hit: PolicyHit, language: str, trace: list[str], by: str, usage=None) -> PartResult:
        reply = hit.reply.get(language) or hit.reply["en"]
        if hit.action == "refuse":
            return PartResult(ask, "clarify", reply, intent=hit.intent, decided_by=by, trace=trace, usage=usage or {})
        return PartResult(ask, "handover", reply, intent=hit.intent, reason=hit.intent, urgent=hit.urgent,
                          next_step=hit.next_step, decided_by=by, trace=trace, usage=usage or {})

    def _combine(self, message: str, parts: list[PartResult], principal: Principal, conversation: Conversation,
                 language: str) -> Response:
        if any(p.action == "handover" for p in parts):
            action = "handover"
        elif any(p.action == "clarify" for p in parts):
            action = "clarify"
        else:
            action = "answer"
        if len(parts) == 1:
            reply = parts[0].reply
        else:
            answered, shown = [], set()
            for p in parts:
                if p.action != "answer":
                    continue
                text = p.reply
                for e in p.evidence:
                    if e.quote in shown:
                        text = text.replace(e.quote, "").strip()
                    shown.add(e.quote)
                if text and not text.startswith("Source:"):
                    answered.append(re.sub(r"(?<=[.!?]) {2,}", " ", text))
            rest = list(dict.fromkeys(p.reply for p in parts if p.action != "answer"))
            if answered and rest:
                reply = "\n\n".join(answered) + "\n\n" + LEAD_IN.get(language, LEAD_IN["en"]) + " ".join(rest)
            else:
                reply = "\n\n".join(answered + rest)
        if (action == "answer" and language in ENGLISH_ONLY and detect_language(reply) != language
                and not all(p.intent == "small_talk" for p in parts)):
            reply = ENGLISH_ONLY[language] + reply
        response = Response(action, reply, parts, language, conversation_id=conversation.conversation_id)
        if action == "handover":
            response.handoff = build_handoff(
                message, parts, principal, conversation, language, reply,
                [p.next_step for p in parts if p.action == "handover"],
                self.settings["conversation"].get("history_turns", 6), self.reason_labels,
            )
        return response


def _add_usage(total: dict, more: dict) -> dict:
    if not more:
        return total
    out = dict(total)
    out["model"] = more.get("model", out.get("model"))
    for k in ("input_tokens", "output_tokens"):
        out[k] = out.get(k, 0) + more.get(k, 0)
    return out
