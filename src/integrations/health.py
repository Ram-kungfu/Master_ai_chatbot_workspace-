"""Render-friendly health endpoints."""
import os
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "version": "2.0.0"}


@router.get("/readiness")
def readiness():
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
