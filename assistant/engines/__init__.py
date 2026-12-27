from __future__ import annotations


def make_engine(name: str, kb, settings, policy_intents: list[str], **kwargs):
    if name == "offline":
        from .offline import OfflineEngine

        return OfflineEngine(kb)
    if name == "claude":
        from .claude import ClaudeEngine

        return ClaudeEngine(kb, settings, policy_intents, **kwargs)
    if name == "gemini":
        from .gemini import GeminiEngine

        return GeminiEngine(kb, settings, policy_intents, **kwargs)
    raise ValueError(f"Unknown engine '{name}'. Use 'offline', 'claude' or 'gemini'.")
