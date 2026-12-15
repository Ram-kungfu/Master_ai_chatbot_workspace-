"""Render-friendly health endpoints + root landing page."""
import os
from fastapi import APIRouter

router = APIRouter()


@router.get("/", include_in_schema=False)
def root():
    """Landing page — Render health check hits this too."""
    return {
        "service": "Master AI Workspace",
        "version": "2.0.0",
        "status": "online",
        "docs": "/docs",
        "health": "/health",
        "endpoints": [
            "/bots",
            "/chat/{bot_id}",
            "/memory/{bot_id}/add",
            "/memory/{bot_id}/query",
            "/whatsapp/webhook",
        ],
    }


@router.get("/readiness")
def readiness():
    """Render readiness probe — ensures disk & config ready."""
    ok = True
    details = {}
    for label, path in [
        ("config_dir", "config"),
        ("data_dir", "data"),
        ("logs_dir", "logs"),
    ]:
        try:
            os.makedirs(path, exist_ok=True)
            details[label] = "ok"
        except OSError as exc:
            ok = False
            details[label] = f"error: {exc}"
    return {"ready": ok, "details": details}
