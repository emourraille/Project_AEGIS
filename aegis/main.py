"""FastAPI application factory with explicit policy enforcement."""
import secrets
import sqlite3
import time
import uuid
from typing import Literal
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, ConfigDict
from .config import Settings
from .policy import authorize_context, inspect_input, inspect_output
from .backend import OllamaBackend, MockBackend, BackendError
from .audit import AuditStore

class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(min_length=1, max_length=4000)
    context_id: Literal["public", "restricted"] = "public"

class Decision(BaseModel):
    request_id: str
    decision: Literal["allowed", "blocked_input", "blocked_access", "blocked_output", "backend_error"]
    reasons: list[str]
    answer: str | None = None

def create_app(settings=None, backend=None):
    settings = settings or Settings.from_env()
    backend = backend if backend is not None else (MockBackend() if settings.backend == "mock" else OllamaBackend(settings))
    audit = AuditStore(settings.database, settings.audit_limit)
    app = FastAPI(title="Project AEGIS", version="0.1.0", description="Synthetic-data AI security gateway lab.")
    bearer = HTTPBearer(auto_error=False)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, exc):
        # FastAPI validation errors can otherwise echo supplied prompt values.
        return JSONResponse(status_code=422, content={"detail": "Invalid request schema."})

    def identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
        if credentials is not None:
            token = credentials.credentials.encode("utf-8")
            if secrets.compare_digest(token, settings.admin_token.encode("utf-8")):
                return "admin"
            if secrets.compare_digest(token, settings.user_token.encode("utf-8")):
                return "user"
        raise HTTPException(401, "Invalid or missing bearer token", headers={"WWW-Authenticate": "Bearer"})

    @app.get("/health")
    def health():
        return {"status": "ok", "backend": settings.backend, "model": settings.model,
                "note": "Gateway liveness only; not a model readiness probe"}

    @app.post("/v1/chat", response_model=Decision)
    def chat(request: ChatRequest, role: str = Depends(identity)):
        start = time.monotonic()
        rid = str(uuid.uuid4())

        def finish(decision, reasons, answer=None):
            try:
                audit.record(rid, role, request.context_id, decision, reasons, round((time.monotonic()-start)*1000))
            except sqlite3.Error:
                raise HTTPException(503, "Audit unavailable; response withheld")
            return Decision(request_id=rid, decision=decision, reasons=reasons, answer=answer)

        context = authorize_context(role, request.context_id)
        if context is None:
            return finish("blocked_access", ["context_not_authorized"])
        findings = inspect_input(request.prompt)
        if findings:
            return finish("blocked_input", [f.code for f in findings])
        try:
            answer = backend.generate(request.prompt, context)
        except BackendError:
            return finish("backend_error", ["model_unavailable"])
        findings = inspect_output(answer)
        if findings:
            return finish("blocked_output", [f.code for f in findings])
        return finish("allowed", [], answer)

    @app.get("/v1/audit")
    def events(limit: int = Query(100, ge=1, le=500), role: str = Depends(identity)):
        if role != "admin":
            raise HTTPException(403, "Administrator role required")
        return audit.recent(limit)

    return app
