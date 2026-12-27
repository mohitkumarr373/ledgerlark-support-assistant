from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"


@dataclass
class Settings:
    raw: dict

    def __getitem__(self, section: str) -> dict:
        return self.raw.get(section, {})

    @property
    def source_paths(self) -> list[Path]:
        return [REPO_ROOT / p for p in self["sources"].get("paths", ["data/articles"])]


def load_settings(path: Path | None = None) -> Settings:
    path = path or CONFIG_DIR / "settings.toml"
    with open(path, "rb") as f:
        return Settings(tomllib.load(f))


def load_policies(path: Path | None = None) -> list[dict]:
    path = path or CONFIG_DIR / "policies.toml"
    with open(path, "rb") as f:
        policies = tomllib.load(f).get("policy", [])
    for p in policies:
        for key in ("intent", "action", "patterns"):
            if key not in p:
                raise ValueError(f"policies.toml: a policy is missing '{key}': {p}")
        if p["action"] not in ("escalate", "refuse"):
            raise ValueError(f"policies.toml: {p['intent']} has unknown action '{p['action']}'")
    return sorted(policies, key=lambda p: -p.get("priority", 0))
