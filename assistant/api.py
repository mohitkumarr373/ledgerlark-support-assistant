from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .access import STAFF_ROLES, AccessError, principal_from_token
from .core import SupportAssistant

app = FastAPI(title="Ledgerlark support assistant", version="2.0")
assistant = SupportAssistant()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = None


@app.get("/health")
def health() -> dict:
    return {"ok": True, "documents": len(assistant.kb.documents), "engine": assistant.engine.name}


@app.post("/api/chat")
def chat(req: ChatRequest, authorization: str | None = Header(default=None)) -> dict:
    try:
        principal = principal_from_token((authorization or "").removeprefix("Bearer ").strip(), assistant.settings)
    except AccessError as e:
        raise HTTPException(status_code=401, detail=str(e)) from e
    response = assistant.chat(req.message, principal, req.conversation_id)
    return response.to_dict() if principal.role in STAFF_ROLES else response.for_customer()
