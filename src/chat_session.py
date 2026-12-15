"""Chat loop with history + RAG + rate limit."""
import json
import os
from datetime import datetime
from typing import Dict, List

from .ai_engine import invoke_ai
from .logger import get_logger
from .security import check_rate_limit

log = get_logger(__name__)

HISTORY_DIR = "data/chat_history"
MAX_HISTORY_TURNS = 20


def _path(bot_id: str) -> str:
    os.makedirs(HISTORY_DIR, exist_ok=True)
    return os.path.join(HISTORY_DIR, f"{bot_id}.json")


def load_history(bot_id: str) -> List[Dict[str, str]]:
    p = _path(bot_id)
    if not os.path.exists(p):
        return []
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_history(bot_id: str, history: List[Dict[str, str]]) -> None:
    trimmed = history[-2 * MAX_HISTORY_TURNS:]
    try:
        with open(_path(bot_id), "w", encoding="utf-8") as f:
            json.dump(trimmed, f, ensure_ascii=False, indent=2)
    except OSError as exc:
        log.warning("History save failed: %s", exc)


def chat_loop(bots: Dict, bot_id: str) -> None:
    if bot_id not in bots:
        print(f"❌ '{bot_id}' नहीं मिला।"); return
    cfg = bots[bot_id]
    history = load_history(bot_id)

    print(f"\n--- {cfg.get('name')} ({cfg.get('domain')}) | {cfg.get('model')} ---")
    print("/back exit | /clear history")

    while True:
        try:
            msg = input(f"\n[{bot_id}] आप: ").strip()
        except (EOFError, KeyboardInterrupt):
            save_history(bot_id, history); return
        if not msg:
            continue
        if msg.lower() in ("/back", "back", "/exit"):
            save_history(bot_id, history); return
        if msg.lower() == "/clear":
            history = []; save_history(bot_id, history)
            print("🧹 History cleared."); continue
        if not check_rate_limit(f"cli:{bot_id}"):
            print("⏳ Rate limit — कुछ सेकंड बाद try करें।"); continue
        reply = invoke_ai(cfg, msg, history=history, bot_id=bot_id)
        print(f"\n[{cfg.get('name')}]:\n{reply}")
        history.append({"role": "user", "content": msg})
        history.append({"role": "assistant", "content": reply})
        log.info("[%s] %s | reply_len=%d",
                 bot_id, datetime.now().isoformat(timespec="seconds"), len(reply))
