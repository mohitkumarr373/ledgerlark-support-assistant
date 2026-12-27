from __future__ import annotations

from .config import Settings
from .schema import Principal


STAFF_ROLES = {"support", "manager"}


class AccessError(Exception):
    pass


def principal_from_token(token: str | None, settings: Settings) -> Principal:
    identities = settings["access"].get("tokens", {})
    if not token or token not in identities:
        raise AccessError("unknown or missing token")
    ident = identities[token]
    return Principal(user_id=ident["user_id"], role=ident["role"])


def principal_for_local_use(role: str | None, settings: Settings) -> Principal:
    role = role or settings["access"].get("default_role", "customer")
    if role not in settings["access"].get("roles", [role]):
        raise AccessError(f"unknown role '{role}'")
    return Principal(user_id=f"local-{role}", role=role)
