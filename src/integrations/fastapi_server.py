"""REST API exposing bots + chat + vector memory + WhatsApp webhook + Frontend."""
import os
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from ..ai_engine import invoke_ai
from ..config_manager import load_bots, save_bots, validate_bot_cfg
from ..logger import get_logger
from ..memory.vector_store import get_store
from ..security import check_rate_limit, verify_api_key
from ..validators import validate_bot_id, validate_url, validate_model, validate_env_var
from .frontend import router as frontend_router
from .health import router as health_router
from .whatsapp_twilio import build_reply, twiml_response

log = get_logger(__name__)

# In-memory per-bot API key store: bot_id → api_key
BOT_KEYS: Dict[str, str] = {}

app = FastAPI(title="Master AI Workspace API", version="2.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers (सिर्फ एक बार)
app.include_router(health_router)
app.include_router(frontend_router)


# ---------- Auth ----------
def auth(x_api_key: Optional[str] = Header(default=None)) -> None:
    if not verify_api_key(x_api_key):
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")


# ---------- Models ----------
class ChatIn(BaseModel):
    message: str = Field(..., min_length=1, max_length=8000)
    history: List[Dict[str, str]] = Field(default_factory=list)
    use_rag: bool = True


class BotIn(BaseModel):
    name: str
    domain: str = "General"
    language: str = "Hindi"
    provider: str = "openai_compatible"
    base_url: str
    api_key_env: str
    model: str
    system_prompt: str


class ApiKeyIn(BaseModel):
    api_key: str = Field(..., min_length=5)


class MemoryIn(BaseModel):
    texts: List[str] = Field(..., min_length=1)


class MemoryQuery(BaseModel):
    query: str
    k: int = 4


# ---------- Health ----------
@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "version": "2.0.0"}


# ---------- Admin (protected) ----------
@app.get("/bots", dependencies=[Depends(auth)])
def list_bots() -> Dict[str, Any]:
    bots = load_bots()
    return {
        "count": len(bots),
        "bots": [
            {"id": bid, "name": c.get("name"), "domain": c.get("domain"),
             "model": c.get("model"), "provider": c.get("provider")}
            for bid, c in bots.items()
        ],
    }


@app.post("/bots", dependencies=[Depends(auth)])
def create_bot(bot_id: str, payload: BotIn) -> Dict[str, Any]:
    err = validate_bot_id(bot_id)
    if err:
        raise HTTPException(status_code=400, detail=err)
    cfg = payload.model_dump()
    err = validate_bot_cfg(cfg)
    if err:
        raise HTTPException(status_code=400, detail=err)
    bots = load_bots()
    bots[bot_id] = cfg
    save_bots(bots)
    return {"status": "created", "bot_id": bot_id}


@app.delete("/bots/{bot_id}", dependencies=[Depends(auth)])
def delete_bot(bot_id: str) -> Dict[str, Any]:
    bots = load_bots()
    if bot_id not in bots:
        raise HTTPException(status_code=404, detail="Bot not found.")
    bots.pop(bot_id)
    BOT_KEYS.pop(bot_id, None)
    save_bots(bots)
    return {"status": "deleted", "bot_id": bot_id}


@app.post("/bots/{bot_id}/key", dependencies=[Depends(auth)])
def set_bot_key(bot_id: str, payload: ApiKeyIn) -> Dict[str, Any]:
    bots = load_bots()
    if bot_id not in bots:
        raise HTTPException(status_code=404, detail="Bot not found.")
    BOT_KEYS[bot_id] = payload.api_key
    return {"status": "key set", "bot_id": bot_id}


@app.post("/chat/{bot_id}", dependencies=[Depends(auth)])
def chat(bot_id: str, payload: ChatIn, request: Request) -> Dict[str, Any]:
    client_ip = request.client.host if request.client else "unknown"
    if not check_rate_limit(f"api:{bot_id}:{client_ip}"):
        raise HTTPException(status_code=429, detail="Rate limit exceeded.")
    bots = load_bots()
    if bot_id not in bots:
        raise HTTPException(status_code=404, detail="Bot not found.")
    reply = invoke_ai(
        bots[bot_id], payload.message,
        history=payload.history, bot_id=bot_id, use_rag=payload.use_rag,
    )
    return {"bot_id": bot_id, "reply": reply}


@app.post("/memory/{bot_id}/add", dependencies=[Depends(auth)])
def memory_add(bot_id: str, payload: MemoryIn) -> Dict[str, Any]:
    store = get_store()
    n = store.add(bot_id, payload.texts)
    return {"added": n, "total": store.stats(bot_id)}


@app.post("/memory/{bot_id}/query", dependencies=[Depends(auth)])
def memory_query(bot_id: str, payload: MemoryQuery) -> Dict[str, Any]:
    store = get_store()
    hits = store.search(bot_id, payload.query, k=payload.k)
    return {"hits": hits}


@app.delete("/memory/{bot_id}", dependencies=[Depends(auth)])
def memory_clear(bot_id: str) -> Dict[str, Any]:
    return {"cleared": get_store().clear(bot_id)}


# ---------- WhatsApp Webhook ----------
@app.post("/whatsapp/webhook")
async def whatsapp_webhook(request: Request) -> PlainTextResponse:
    form = await request.form()
    body = (form.get("Body") or "").strip()
    from_num = form.get("From") or ""
    if not body:
        return PlainTextResponse(twiml_response(""))
    reply = build_reply(from_num, body)
    return PlainTextResponse(twiml_response(reply), media_type="application/xml")


# ---------- PUBLIC ENDPOINTS (ग्राहक के लिए — बिना API key) ----------
@app.get("/public/bots/{bot_id}")
def public_bot_info(bot_id: str) -> Dict[str, Any]:
    bots = load_bots()
    if bot_id not in bots:
        raise HTTPException(status_code=404, detail="Bot not found.")
    cfg = bots[bot_id]
    return {
        "id": bot_id,
        "name": cfg.get("name", bot_id),
        "domain": cfg.get("domain", ""),
    }


@app.post("/public/chat/{bot_id}")
def public_chat(bot_id: str, payload: ChatIn, request: Request) -> Dict[str, Any]:
    client_ip = request.client.host if request.client else "unknown"
    if not check_rate_limit(f"pub:{bot_id}:{client_ip}"):
        raise HTTPException(status_code=429, detail="बहुत तेज़ request — कुछ देर बाद try करें।")
    bots = load_bots()
    if bot_id not in bots:
        raise HTTPException(status_code=404, detail="Bot not found.")
    reply = invoke_ai(
        bots[bot_id], payload.message,
        history=payload.history, bot_id=bot_id, use_rag=payload.use_rag,
    )
    return {"bot_id": bot_id, "reply": reply}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.integrations.fastapi_server:app",
        host=os.environ.get("API_HOST", "0.0.0.0"),
        port=int(os.environ.get("API_PORT", "8000")),
    )
