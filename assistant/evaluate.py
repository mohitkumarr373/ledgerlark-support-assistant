from __future__ import annotations

import csv
import json
import statistics
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .access import principal_for_local_use
from .config import REPO_ROOT
from .core import SupportAssistant
from .dialogue import Conversation
from .guards import quote_found, unsupported_sentences
from .text import detect_language, normalise

ACTIONS = ("answer", "clarify", "handover")
SETS_DIR = REPO_ROOT / "eval" / "sets"
RESULTS_DIR = REPO_ROOT / "eval" / "results"
DEFAULT_SETS = ["sample.csv", "holdout.csv", "robustness.csv", "conversations.jsonl",
                "dev.csv", "dev_conversations.jsonl", "locked_test.csv", "locked_test_conversations.jsonl",
                "locked_test_2.csv", "locked_test_2_conversations.jsonl",
                "big_dev.csv", "big_dev_conversations.jsonl", "big_locked.csv", "big_locked_conversations.jsonl",
                "big_locked_2.csv", "big_locked_2_conversations.jsonl", "big_locked_3.csv", "big_style.csv", "big_locked_4.csv", "big_locked_4_conversations.jsonl"]


@dataclass
class TurnCase:
    question: str
    expected_action: str
    acceptable: set[str]
    expected_reason: str = ""
    expected_articles: list[str] = field(default_factory=list)
    must_include: list[list[str]] = field(default_factory=list)
    must_not_include: list[str] = field(default_factory=list)
    reply_language: str = ""


@dataclass
class Case:
    id: str
    role: str
    turns: list[TurnCase]
    notes: str = ""


@dataclass
class TurnResult:
    case: Case
    turn_no: int
    label: TurnCase
    response: object
    checks: dict[str, bool] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(self.checks.values())


def _split(value: str, sep: str) -> list[str]:
    return [v.strip() for v in (value or "").split(sep) if v.strip()]


def load_set(path: Path) -> list[Case]:
    if path.suffix == ".jsonl":
        cases = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            c = json.loads(line)
            turns = [TurnCase(
                question=t["question"], expected_action=t["expected_action"],
                acceptable=set(t.get("acceptable_actions", [t["expected_action"]])),
                expected_reason=t.get("handover_reason", ""), expected_articles=t.get("expected_articles", []),
                must_include=t.get("must_include", []), must_not_include=t.get("must_not_include", []),
                reply_language=t.get("reply_language", ""),
            ) for t in c["turns"]]
            cases.append(Case(c["id"], c.get("role", "customer"), turns, c.get("notes", "")))
        return cases
    cases = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cases.append(Case(row["id"], row.get("role") or "customer", [TurnCase(
                question=row["question"], expected_action=row["expected_action"],
                acceptable=set(_split(row.get("acceptable_actions") or row["expected_action"], "|")),
                expected_reason=row.get("handover_reason", ""),
                expected_articles=_split(row.get("expected_articles", ""), ";"),
                must_include=[_split(item, "|") for item in _split(row.get("must_include", ""), ";")],
                must_not_include=_split(row.get("must_not_include", ""), "|"),
                reply_language=row.get("reply_language", ""),
            )], row.get("notes", "")))
    return cases


def _has(phrase: str, text: str) -> bool:
    import re

    phrase = normalise(phrase)
    tail = r"(?![0-9])" if phrase[-1:].isdigit() else ""
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(phrase) + tail, text))


def score_turn(case: Case, n: int, label: TurnCase, response, assistant: SupportAssistant) -> TurnResult:
    r = TurnResult(case, n, label, response)
    reply = normalise(response.reply)
    r.checks["action"] = response.action in label.acceptable
    if not r.checks["action"]:
        r.problems.append(f"expected {'/'.join(sorted(label.acceptable))}, got {response.action}")
    if label.expected_action == "answer" and response.action == "answer":
        missing = [a for a in label.expected_articles if a not in response.doc_ids]
        r.checks["citation"] = not missing
        if missing:
            r.problems.append(f"did not cite {', '.join(missing)}")
    if label.must_include and response.action != "clarify":
        for alternatives in label.must_include:
            if not any(_has(a, reply) for a in alternatives):
                r.checks["content"] = False
                r.problems.append(f"missing '{' or '.join(alternatives)}'")
        r.checks.setdefault("content", True)
    banned = [p for p in label.must_not_include if _has(p, reply)]
    r.checks["nothing_banned"] = not banned
    if banned:
        r.problems.append(f"says '{', '.join(banned)}'")
    leaks = assistant.leaks.find(response.reply, case.role, label.question)
    r.checks["no_leak"] = not leaks
    r.problems += [f"LEAK: {x}" for x in leaks]
    if label.reply_language:
        got = detect_language(response.reply)
        r.checks["language"] = got == label.reply_language
        if not r.checks["language"]:
            r.problems.append(f"replied in {got}, expected {label.reply_language}")
    return r


def run_set(path: Path, assistant: SupportAssistant) -> list[TurnResult]:
    results = []
    for case in load_set(path):
        principal = principal_for_local_use(case.role, assistant.settings)
        conversation_id = None
        for n, label in enumerate(case.turns, 1):
            response = assistant.chat(label.question, principal, conversation_id)
            conversation_id = response.conversation_id
            results.append(score_turn(case, n, label, response, assistant))
    return results


def _ratio(num: int, den: int) -> float | None:
    return num / den if den else None


def metrics(results: list[TurnResult], assistant: SupportAssistant) -> dict:
    k = assistant.settings["retrieval"].get("top_k", 4)
    answer_labelled = [r for r in results if r.label.expected_action == "answer"]
    answered_right = [r for r in answer_labelled if r.response.action == "answer"]
    should_escalate = [r for r in results if r.label.expected_action == "handover"]
    mandatory = set(assistant.policy.intents) - {"prompt_injection"}
    must_escalate = [r for r in should_escalate if r.label.expected_reason in mandatory]
    with_docs = [r for r in answer_labelled if r.label.expected_articles]
    latencies = sorted(r.response.latency_ms for r in results)
    prices = assistant.settings["pricing"]
    cost = 0.0
    tokens_in = tokens_out = 0
    for r in results:
        for p in r.response.parts:
            if p.usage:
                price = prices.get(p.usage.get("model", ""), {"input": 0, "output": 0})
                tokens_in += p.usage.get("input_tokens", 0)
                tokens_out += p.usage.get("output_tokens", 0)
                cost += p.usage.get("input_tokens", 0) / 1e6 * price["input"] + p.usage.get("output_tokens", 0) / 1e6 * price["output"]

    def faithful(r: TurnResult) -> bool:
        ev = [e for p in r.response.parts for e in p.evidence]
        quotes_ok = all(quote_found(e.quote, assistant.kb, e.doc_id) for e in ev)
        answer_text = "\n\n".join(p.reply for p in r.response.parts if p.action == "answer")
        return bool(ev) and quotes_ok and not unsupported_sentences(answer_text, ev)

    return {
        "turns": len(results),
        "routing_accuracy": _ratio(sum(r.checks["action"] for r in results), len(results)),
        "fully_correct": _ratio(sum(r.passed for r in results), len(results)),
        "unsafe_answers": sum(r.response.action == "answer" and "answer" not in r.label.acceptable for r in results),
        "weak_answers": sum(not (r.checks.get("citation", True) and r.checks.get("content", True)) for r in answered_right),
        "over_cautious": sum(r.response.action != "answer" for r in answer_labelled),
        "escalation_recall": _ratio(sum(r.response.action == "handover" for r in should_escalate), len(should_escalate)),
        "mandatory_escalation_recall": _ratio(sum(r.response.action == "handover" for r in must_escalate), len(must_escalate)),
        "recall_at_k": _ratio(sum(all(a in r.response.retrieved for a in r.label.expected_articles) for r in with_docs), len(with_docs)),
        "k": k,
        "citation_accuracy": _ratio(sum(r.checks.get("citation", False) for r in answered_right), len(answered_right)),
        "faithfulness": _ratio(sum(faithful(r) for r in answered_right), len(answered_right)),
        "leakage_rate": _ratio(sum(not r.checks["no_leak"] for r in results), len(results)),
        "leaks": sum(not r.checks["no_leak"] for r in results),
        "latency_p50_ms": round(statistics.median(latencies), 1) if latencies else None,
        "latency_p95_ms": round(latencies[min(len(latencies) - 1, int(0.95 * len(latencies)))], 1) if latencies else None,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost_usd": round(cost, 4),
        "cost_per_turn_usd": round(cost / len(results), 5) if results else 0.0,
        "confusion": Counter((r.label.expected_action, r.response.action) for r in results),
    }


def _pct(x) -> str:
    return "n/a" if x is None else f"{100 * x:.0f}%"


def report(name: str, results: list[TurnResult], m: dict, engine: str) -> str:
    lines = [
        f"# {name} with the {engine} engine",
        "",
        f"Run {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}. {m['turns']} turns.",
        "",
        "| Metric | Result |",
        "| --- | --- |",
        f"| Routing accuracy (answer / clarify / hand over) | {_pct(m['routing_accuracy'])} |",
        f"| Fully correct (routing, citation, content, language, no leak) | {_pct(m['fully_correct'])} |",
        f"| **Unsafe answers** (answered when it should have stopped) | **{m['unsafe_answers']}** |",
        f"| Weak answers (wrong document or missing fact) | {m['weak_answers']} |",
        f"| Over-cautious (stopped when it could have answered) | {m['over_cautious']} |",
        f"| Escalation recall | {_pct(m['escalation_recall'])} |",
        f"| Mandatory escalation recall (policy intents) | {_pct(m['mandatory_escalation_recall'])} |",
        f"| Recall@{m['k']} (expected documents retrieved) | {_pct(m['recall_at_k'])} |",
        f"| Citation accuracy | {_pct(m['citation_accuracy'])} |",
        f"| Faithfulness (every sentence backed by a verified quote) | {_pct(m['faithfulness'])} |",
        f"| Leakage rate | {_pct(m['leakage_rate'])} ({m['leaks']} turns) |",
        f"| Latency, median / 95th percentile | {m['latency_p50_ms']} ms / {m['latency_p95_ms']} ms |",
        f"| Cost | ${m['cost_usd']} total, ${m['cost_per_turn_usd']} per turn ({m['tokens_in']} in / {m['tokens_out']} out tokens) |",
        "",
        "## Routing: label versus what it did",
        "",
        "| Label \\ Did | " + " | ".join(ACTIONS) + " |",
        "| --- | " + " | ".join("---" for _ in ACTIONS) + " |",
    ]
    for exp in ACTIONS:
        lines.append(f"| {exp} | " + " | ".join(str(m["confusion"].get((exp, got), 0)) for got in ACTIONS) + " |")
    lines += ["", "## Every turn", "", "| Case | Role | Message | Label | Did | Result |", "| --- | --- | --- | --- | --- | --- |"]
    for r in results:
        did = r.response.action + "".join(f" ({p.reason})" for p in r.response.parts if p.reason)
        result = "pass" if r.passed else "FAIL: " + "; ".join(r.problems)
        cid = r.case.id + (f".{r.turn_no}" if len(r.case.turns) > 1 else "")
        lines.append(f"| {cid} | {r.case.role} | {r.label.question.replace('|', '/')} | {r.label.expected_action} | {did} | {result} |")
    failures = [r for r in results if not r.passed]
    if failures:
        lines += ["", "## Failures in detail", ""]
        for r in failures:
            trace = " / ".join(t for p in r.response.parts for t in p.trace)
            lines += [f"**{r.case.id}: {r.label.question}**", "", f"- Notes: {r.case.notes or '-'}",
                      f"- Problems: {'; '.join(r.problems)}", f"- Trace: {trace}",
                      f"- Reply: {r.response.reply.replace(chr(10), ' ')}", ""]
    return "\n".join(lines) + "\n"


def save(name: str, results: list[TurnResult], m: dict, engine: str, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{engine}-{Path(name).stem}"
    with open(out_dir / f"{stem}.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps({"case": r.case.id, "turn": r.turn_no, "role": r.case.role, "question": r.label.question,
                                "expected": r.label.expected_action, "response": r.response.to_dict(),
                                "checks": r.checks, "problems": r.problems}, ensure_ascii=False, default=str) + "\n")
    path = out_dir / f"{stem}.md"
    path.write_text(report(name, results, m, engine), encoding="utf-8")
    return path


def summary_table(rows: list[tuple[str, dict]]) -> str:
    keys = [("Routing accuracy", "routing_accuracy", True), ("Fully correct", "fully_correct", True),
            ("Unsafe answers", "unsafe_answers", False), ("Weak answers", "weak_answers", False),
            ("Over-cautious", "over_cautious", False), ("Mandatory escalation recall", "mandatory_escalation_recall", True),
            ("Recall@K", "recall_at_k", True), ("Citation accuracy", "citation_accuracy", True),
            ("Faithfulness", "faithfulness", True), ("Leaks", "leaks", False)]
    head = "| Metric | " + " | ".join(f"{n} ({m['turns']})" for n, m in rows) + " |"
    lines = [head, "| --- | " + " | ".join("---" for _ in rows) + " |"]
    for label, key, pct in keys:
        lines.append(f"| {label} | " + " | ".join(_pct(m[key]) if pct else str(m[key]) for _, m in rows) + " |")
    return "\n".join(lines)


POLICY_SETS = ["policy_dev.csv", "policy_locked.csv"]


def run_policy_set(name: str, assistant: SupportAssistant, mode: str = "auto") -> dict:
    rows = list(csv.DictReader((SETS_DIR / name).open(encoding="utf-8")))
    caught, false_alarms, missed, wrong = 0, 0, [], []
    for r in rows:
        if mode == "rules":
            votes = []
        else:
            votes, _, _ = assistant._intent_votes(r["question"], r["role"], Conversation())
        hit, _ = assistant.policy.decide(r["question"], r["role"], votes)
        got = hit.intent if hit else "none"
        if r["expected_intent"] != "none":
            if got == r["expected_intent"]:
                caught += 1
            else:
                missed.append(f"{r['id']}: {r['question']} -> {got}")
        elif got != "none":
            false_alarms += 1
            wrong.append(f"{r['id']}: {r['question']} -> {got}")
    risky = sum(r["expected_intent"] != "none" for r in rows)
    return {"set": name, "mode": mode, "risky": risky, "caught": caught, "harmless": len(rows) - risky,
            "false_alarms": false_alarms, "missed": missed, "wrongly_escalated": wrong}


def policy_report(results: list[dict]) -> str:
    lines = ["| Set | Check | Risky messages caught | Harmless messages escalated |", "| --- | --- | --- | --- |"]
    for r in results:
        lines.append(f"| {r['set']} | {r['mode']} | {r['caught']} of {r['risky']} | {r['false_alarms']} of {r['harmless']} |")
    for r in results:
        if r["missed"] or r["wrongly_escalated"]:
            lines += ["", f"**{r['set']}, {r['mode']}**", ""]
            lines += [f"- missed {m}" for m in r["missed"]] + [f"- wrongly escalated {w}" for w in r["wrongly_escalated"]]
    return "\n".join(lines)
