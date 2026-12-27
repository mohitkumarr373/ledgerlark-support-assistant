from __future__ import annotations

from .config import load_settings
from .engines import make_engine

PROBE = {"type": "object", "properties": {"ok": {"type": "string"}}, "required": ["ok"], "additionalProperties": False}


def probe(engine) -> tuple[bool, str]:
    try:
        done = engine.complete("Reply with JSON only.", [{"role": "user", "content": 'Answer with {"ok": "yes"}.'}],
                               PROBE, 2000, "low")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"
    if not done.finished:
        return False, f"the model stopped early ({done.stop})"
    return True, done.text.strip()[:80]


def main(engine_name: str, model: str | None = None, client=None) -> int:
    settings = load_settings()
    if model:
        candidates = [model]
    elif engine_name == "gemini":
        from .engines.gemini import FREE_MODELS

        first = settings["engine"].get("gemini_model", FREE_MODELS[0])
        candidates = [first] + [m for m in FREE_MODELS if m != first]
    else:
        candidates = [None]
    kwargs = {"client": client} if client is not None else {}
    if engine_name == "gemini":
        kwargs.update(per_minute=0, retries=1)
    for m in candidates:
        try:
            engine = make_engine(engine_name, None, settings, [], model=m, **kwargs)
        except Exception as e:
            print(f"Could not start the {engine_name} engine: {e}")
            return 1
        ok, said = probe(engine)
        print(f"{engine.model}: {'works' if ok else 'failed'} ({said})")
        if ok:
            tip = "" if m == candidates[0] and not model else f" --model {engine.model}"
            print(f"\nReady. Run: python -m assistant benchmark --engines offline,{engine_name}{tip} --limit 3")
            return 0
        if "ModelRejected" in said and ("API key" in said or "PERMISSION_DENIED" in said):
            print("\nThe key itself was refused, so trying other models would not help. Make a new key at aistudio.google.com/apikey.")
            return 1
    print("\nNo model worked. The lines above show what Google said for each one.")
    return 1
