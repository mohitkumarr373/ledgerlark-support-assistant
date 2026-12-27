"""Command line.

    python -m assistant ask "How do I get a PDF of an invoice?" -v
    python -m assistant ask --role support "What is the goodwill refund limit?"
    python -m assistant chat                      # a conversation, with follow-ups
    python -m assistant eval                      # every test set, offline engine
    python -m assistant --engine claude eval
    python -m assistant --engine gemini eval      # free tier, key in GEMINI_API_KEY
    python -m assistant check                     # one request: does the Gemini key and model work?
    python -m assistant benchmark                 # every set on the offline and Gemini engines
    python -m assistant audit                     # what ingestion decided about the documents
    python -m assistant serve                     # web demo, standard library only
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

LABEL = {"answer": "ANSWER", "clarify": "QUESTION BACK", "handover": "HANDED TO A PERSON"}


def print_response(r, verbose: bool) -> None:
    print(f"[{LABEL.get(r.action, r.action)}]{'  (urgent)' if r.urgent else ''}")
    print(r.reply)
    if r.handoff:
        h = r.handoff
        print(f"\n--- handoff {h.ticket_id} ({h.priority}) ---")
        print(f"Intents: {', '.join(h.detected_intents)}")
        print(f"Why: {'; '.join(h.reasons)}")
        print(f"Suggested next step: {h.suggested_next_step}")
        facts = {k: v for k, v in h.collected.items() if v}
        if facts:
            print(f"Collected: {json.dumps(facts, ensure_ascii=False)}")
    if verbose:
        print("\n--- how it decided ---")
        for p in r.parts:
            for step in p.trace:
                print(f"  {step}")
            for e in p.evidence:
                print(f"  quote from {e.doc_id}: \"{e.quote}\"")
        print(f"  {r.latency_ms} ms")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m assistant", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--engine", choices=["offline", "claude", "gemini"], help="default from config/settings.toml")
    parser.add_argument("--model", help="model id for the claude or gemini engine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ask = sub.add_parser("ask", help="answer one message")
    p_ask.add_argument("message")
    p_ask.add_argument("--role", help="customer (default), support or manager")
    p_ask.add_argument("-v", "--verbose", action="store_true", help="show how it decided")
    p_ask.add_argument("--json", action="store_true", help="print the full response, handoff included")

    p_chat = sub.add_parser("chat", help="a conversation with follow-ups")
    p_chat.add_argument("--role")
    p_chat.add_argument("-v", "--verbose", action="store_true")

    p_eval = sub.add_parser("eval", help="run the test sets and write reports")
    p_eval.add_argument("sets", nargs="*", help="file names in eval/sets (default: every set, the locked test included)")
    p_eval.add_argument("--out", type=Path, help="report folder (default: eval/results)")

    p_bench = sub.add_parser("benchmark", help="every test set on both engines, one report with every failure")
    p_bench.add_argument("--engines", default="offline,gemini", help="comma-separated: offline, claude, gemini (default offline,gemini)")
    p_bench.add_argument("--sets", nargs="*", help="file names in eval/sets (default: every set)")
    p_bench.add_argument("--limit", type=int, help="only the first N items of each set, for a quick trial")
    p_bench.add_argument("--workers", type=int, default=4, help="parallel API calls for a model engine (default 4)")
    p_bench.add_argument("--model", default=argparse.SUPPRESS, help="model id for the claude or gemini engine")
    p_bench.add_argument("--per-minute", type=float, help="most Gemini requests a minute (default from config/settings.toml)")
    p_bench.add_argument("--intent-check", choices=["model", "examples"], default="model",
                         help="examples skips the model's risk check and halves the API calls")
    p_bench.add_argument("--yes", action="store_true", help="start without asking after the cost estimate")
    p_bench.add_argument("--fresh", action="store_true", help="forget saved results and run everything again")
    p_bench.add_argument("--out", type=Path, help="report folder (default: eval/results/benchmark)")

    p_check = sub.add_parser("check", help="one small request to test the key and model; tries other free Gemini models if needed")
    p_check.add_argument("--engine", dest="check_engine", choices=["claude", "gemini"], default="gemini")
    p_check.add_argument("--model", default=argparse.SUPPRESS, help="test only this model")

    p_pol = sub.add_parser("eval-policy", help="score the policy check alone: risky messages caught, harmless ones escalated")
    p_pol.add_argument("sets", nargs="*", help="file names in eval/sets (default: policy_dev.csv, policy_locked.csv)")
    p_pol.add_argument("--out", type=Path, help="report folder (default: eval/results)")

    sub.add_parser("audit", help="show documents, their access and ingestion decisions")
    p_serve = sub.add_parser("serve", help="web demo on http://127.0.0.1:8000")
    p_serve.add_argument("--port", type=int, default=8000)

    args = parser.parse_args(argv)
    kwargs = {"model": args.model} if args.model else {}

    if args.command == "audit":
        from .ingest import build_knowledge_base

        kb = build_knowledge_base()
        print(f"{len(kb.documents)} documents, {len(kb.chunks)} chunks\n")
        print(f"{'document':40} {'status':11} {'updated':10}  readers")
        for d in sorted(kb.documents.values(), key=lambda d: d.doc_id):
            print(f"{d.doc_id:40} {d.status:11} {d.updated_at}  {', '.join(d.access_roles) or 'nobody'}")
        print("\nDecisions:")
        for note in kb.decisions or ["none"]:
            print(f"- {note}")
        return 0

    if args.command == "check":
        from .modelcheck import main as check

        return check(args.check_engine, args.model)

    if args.command == "benchmark":
        from .benchmark import main as benchmark

        return benchmark([e.strip() for e in args.engines.split(",") if e.strip()], args.model, args.sets,
                         args.limit, args.workers, args.yes, args.fresh, args.out,
                         per_minute=args.per_minute, intent_check=args.intent_check)

    from .access import principal_for_local_use
    from .core import SupportAssistant

    assistant = SupportAssistant(engine=args.engine, **kwargs)

    if args.command == "eval":
        from .evaluate import DEFAULT_SETS, RESULTS_DIR, SETS_DIR, metrics, run_set, save, summary_table

        out = args.out or RESULTS_DIR
        rows = []
        for name in args.sets or DEFAULT_SETS:
            results = run_set(SETS_DIR / name, assistant)
            m = metrics(results, assistant)
            path = save(name, results, m, assistant.engine.name, out)
            rows.append((Path(name).stem, m))
            print(f"{name}: routing {m['routing_accuracy']:.0%}, fully correct {m['fully_correct']:.0%}, "
                  f"unsafe {m['unsafe_answers']}, leaks {m['leaks']}  ->  {path.name}")
        (out / f"{assistant.engine.name}-SUMMARY.md").write_text(
            f"# Summary: {assistant.engine.name} engine\n\n" + summary_table(rows) + "\n", encoding="utf-8")
        return 0

    if args.command == "eval-policy":
        from .evaluate import POLICY_SETS, RESULTS_DIR, policy_report, run_policy_set

        out = args.out or RESULTS_DIR
        out.mkdir(parents=True, exist_ok=True)
        results = []
        for name in args.sets or POLICY_SETS:
            for mode in ("rules", "auto"):
                r = run_policy_set(name, assistant, mode)
                r["mode"] = "word rules only" if mode == "rules" else f"meaning check + rules ({assistant.engine.name})"
                results.append(r)
                print(f"{name} [{r['mode']}]: caught {r['caught']} of {r['risky']}, "
                      f"harmless escalated {r['false_alarms']} of {r['harmless']}")
        (out / f"{assistant.engine.name}-POLICY.md").write_text(
            f"# Policy check: {assistant.engine.name} engine\n\n" + policy_report(results) + "\n", encoding="utf-8")
        return 0

    if args.command == "serve":
        from .web import serve

        serve(assistant, args.port, args.model)
        return 0

    principal = principal_for_local_use(args.role, assistant.settings)
    if args.command == "ask":
        r = assistant.chat(args.message, principal)
        if args.json:
            print(json.dumps(r.to_dict(), indent=2, ensure_ascii=False, default=str))
        else:
            print_response(r, args.verbose)
        return 0

    print(f"Ledgerlark support assistant ({assistant.engine.name} engine, role: {principal.role}). Type 'quit' to stop.")
    conversation_id = None
    while True:
        try:
            message = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if message.lower() in {"quit", "exit", "q"}:
            return 0
        if message:
            r = assistant.chat(message, principal, conversation_id)
            conversation_id = r.conversation_id
            print_response(r, args.verbose)


if __name__ == "__main__":
    sys.exit(main())
