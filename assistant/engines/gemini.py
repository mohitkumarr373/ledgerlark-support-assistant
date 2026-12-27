from __future__ import annotations

import os
import re
import time

from .model import Completion, DailyLimitReached, ModelEngine, ModelRejected, NoFreeQuota, RateLimiter, retry_after

LEVELS = {"minimal": "minimal", "low": "low", "medium": "medium", "high": "high", "xhigh": "high", "max": "high"}
FREE_MODELS = ["gemini-3.5-flash", "gemini-3.1-flash-lite", "gemini-2.5-flash", "gemini-2.5-flash-lite"]


def google_error(e: Exception) -> dict:
    details = getattr(e, "details", None)
    body = details.get("error", details) if isinstance(details, dict) else {}
    message = (body.get("message") if isinstance(body, dict) else None) or getattr(e, "message", None) or str(e)
    quotas, retry = [], None
    for d in (body.get("details", []) if isinstance(body, dict) else []):
        for v in d.get("violations", []) if isinstance(d, dict) else []:
            quotas.append({"id": v.get("quotaId", ""), "metric": v.get("quotaMetric", ""), "limit": str(v.get("quotaValue", ""))})
        if isinstance(d, dict) and d.get("retryDelay"):
            retry = d["retryDelay"]
    for limit in re.findall(r"limit:\s*(\d+)", message):
        if not any(q["limit"] == limit for q in quotas):
            quotas.append({"id": "", "metric": "", "limit": limit})
    return {"code": getattr(e, "code", None), "status": getattr(e, "status", "") or "", "message": " ".join(str(message).split()),
            "quotas": quotas, "retry": retry}


def describe(info: dict) -> str:
    parts = [f"Google said: {info['code']} {info['status']}: {info['message'][:400]}"]
    for q in info["quotas"]:
        parts.append(f"quota {q['id'] or q['metric'] or '?'} limit {q['limit'] or '?'}")
    if info["retry"]:
        parts.append(f"retry after {info['retry']}")
    return " | ".join(parts)


def classify(info: dict) -> str:
    if info["code"] != 429:
        return "retry" if info["code"] in (500, 503, 504) else "stop"
    if any(q["limit"] == "0" for q in info["quotas"]):
        return "no_free_quota"
    ids = [q["id"] or q["metric"] for q in info["quotas"]]
    if ids and all("PerDay" in i or "per_day" in i.lower() for i in ids):
        return "daily"
    return "retry"


class GeminiEngine(ModelEngine):
    name = "gemini"
    default_model = FREE_MODELS[0]

    def __init__(self, kb, settings, policy_intents: list[str], model: str | None = None, client=None,
                 per_minute: float | None = None, retries: int | None = None, **_):
        super().__init__(kb, settings, policy_intents, model)
        cfg = settings["engine"]
        self.retries = retries if retries is not None else cfg.get("gemini_retries", 6)
        self.limiter = RateLimiter(per_minute if per_minute is not None else cfg.get("gemini_per_minute", 8))
        if client is None:
            try:
                from google import genai
            except ImportError as e:
                raise RuntimeError("The Gemini engine needs the google-genai package: pip install google-genai") from e
            if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
                raise RuntimeError("Set GEMINI_API_KEY in this Terminal first (a free key comes from aistudio.google.com/apikey).")
            client = genai.Client()
        self.client = client

    def _send(self, **params):
        for attempt in range(self.retries + 1):
            self.limiter.wait()
            try:
                return self.client.models.generate_content(**params)
            except Exception as e:
                if getattr(e, "code", None) is None:
                    dropped = isinstance(e, OSError) or any(w in type(e).__name__ for w in ("Connect", "Read", "Timeout", "Protocol", "Network"))
                    if not dropped or attempt == self.retries:
                        raise
                    time.sleep(min(5 * 2 ** attempt, 60))
                    continue
                info = google_error(e)
                kind = classify(info)
                text = describe(info)
                if kind == "no_free_quota":
                    raise NoFreeQuota(f"{self.model} has no free quota on this key. {text}") from e
                if kind == "daily":
                    raise DailyLimitReached(f"today's free requests for {self.model} are used up. {text}") from e
                if kind == "stop":
                    raise ModelRejected(text) from e
                if attempt == self.retries:
                    raise RuntimeError(f"still busy after {self.retries} retries. {text}") from e
                delay = re.match(r"([0-9.]+)", info["retry"] or "")
                time.sleep(min(float(delay.group(1)) + 1, 120.0) if delay else retry_after(info["message"], attempt))

    def complete(self, system: str, messages: list[dict], schema: dict, max_tokens: int, effort: str) -> Completion:
        contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                    for m in messages]
        config = {
            "system_instruction": system,
            "response_mime_type": "application/json",
            "response_json_schema": schema,
            "max_output_tokens": max_tokens,
        }
        if not self.model.startswith("gemini-2"):
            config["thinking_config"] = {"thinking_level": LEVELS.get(effort, "low")}
        response = self._send(model=self.model, contents=contents, config=config)
        meta = getattr(response, "usage_metadata", None)
        usage = {"model": self.model, "input_tokens": getattr(meta, "prompt_token_count", 0) or 0,
                 "output_tokens": (getattr(meta, "candidates_token_count", 0) or 0) + (getattr(meta, "thoughts_token_count", 0) or 0)}
        candidates = getattr(response, "candidates", None) or []
        stop = str(getattr(candidates[0], "finish_reason", "none")) if candidates else "blocked"
        return Completion(getattr(response, "text", None) or "", stop.endswith("STOP"), stop, usage)
