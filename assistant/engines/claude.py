from __future__ import annotations

from .model import Completion, ModelEngine


class ClaudeEngine(ModelEngine):
    name = "claude"
    default_model = "claude-opus-5-6"

    def __init__(self, kb, settings, policy_intents: list[str], model: str | None = None, client=None, **_):
        super().__init__(kb, settings, policy_intents, model)
        self.use_fallbacks = settings["engine"].get("claude_fallbacks", True)
        if client is None:
            try:
                import anthropic
            except ImportError as e:
                raise RuntimeError("The Claude engine needs the anthropic package: pip install anthropic") from e
            client = anthropic.Anthropic()
        self.client = client

    def complete(self, system: str, messages: list[dict], schema: dict, max_tokens: int, effort: str) -> Completion:
        params = dict(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            cache_control={"type": "ephemeral"},
            output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
            messages=messages,
        )
        if self.use_fallbacks:
            response = self.client.beta.messages.create(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **params)
        else:
            response = self.client.messages.create(**params)
        usage = getattr(response, "usage", None)
        text = next((b.text for b in reversed(response.content) if b.type == "text"), "")
        return Completion(text, response.stop_reason == "end_turn", str(response.stop_reason),
                          {"model": self.model, "input_tokens": getattr(usage, "input_tokens", 0) or 0,
                           "output_tokens": getattr(usage, "output_tokens", 0) or 0})
