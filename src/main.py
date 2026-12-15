"""CLI entry point."""
import os
import sys
from typing import Dict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ai_engine import get_api_key
from src.bot_factory import create_bot_workspace
from src.chat_session import chat_loop
from src.config_manager import load_bots, save_bots
from src.logger import get_logger
from src.memory.vector_store import get_store

log = get_logger(__name__)


def list_all_bots(bots: Dict) -> None:
    print("\n================ ALL BOTS ================")
    if not bots:
        print("कोई बॉट नहीं। /create से बनाएँ।"); return
    for bid, cfg in bots.items():
        env = cfg.get("api_key_env", "")
        p = (cfg.get("provider") or "").lower()
        status = "LOCAL" if p == "ollama" else ("READY" if get_api_key(env) else f"SET {env}")
        print(f"- {bid:20s} | {cfg.get('name'):20s} | {cfg.get('domain'):18s} "
              f"| {cfg.get('model'):28s} | {status}")


def add_memory(bots: Dict, bot_id: str) -> None:
    if bot_id not in bots:
        print(f"❌ '{bot_id}' नहीं मिला।"); return
    print("1) Text lines   2) File path")
    opt = input("विकल्प [1/2]: ").strip()
    try:
        store = get_store()
        if opt == "2":
            path = input("File path: ").strip()
            n = store.add_from_file(bot_id, path)
        else:
            print("बहु-पंक्ति text (खाली पंक्ति = finish):")
            lines = []
            while True:
                line = input()
                if not line.strip():
                    break
                lines.append(line.strip())
            n = store.add(bot_id, lines)
        print(f"✅ {n} chunks added. Total: {store.stats(bot_id)}")
    except Exception as exc:
        print(f"❌ Memory error: {exc}")


def main() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    bots = load_bots()
    print("=" * 62)
    print("  MASTER AI WORKSPACE v2.0 — हर क्षेत्र का चैटबॉट")
    print("=" * 62)

    while True:
        print("\n/create | /list | /chat <id> | /delete <id> | /memory <id> | /reload | /exit")
        try:
            cmd = input("कमांड: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nबाय!"); return
        if not cmd:
            continue
        low = cmd.lower()

        if low in ("/exit", "exit", "/quit"):
            print("बंद।"); return
        elif low == "/create":
            create_bot_workspace(bots)
        elif low == "/list":
            list_all_bots(bots)
        elif low == "/reload":
            bots = load_bots(); print("🔄 Reloaded.")
        elif low.startswith("/chat"):
            parts = cmd.split(maxsplit=1)
            if len(parts) < 2 or not parts[1].strip():
                list_all_bots(bots); target = input("bot_id: ").strip()
            else:
                target = parts[1].strip()
            if target:
                chat_loop(bots, target)
        elif low.startswith("/delete"):
            parts = cmd.split(maxsplit=1)
            if len(parts) < 2:
                print("उदाहरण: /delete my_bot"); continue
            bid = parts[1].strip()
            if bid not in bots:
                print(f"❌ '{bid}' नहीं मिला।"); continue
            if input(f"'{bid}' डिलीट करें? (y/n): ").strip().lower() == "y":
                bots.pop(bid); save_bots(bots); print("🗑️ Deleted.")
        elif low.startswith("/memory"):
            parts = cmd.split(maxsplit=1)
            if len(parts) < 2:
                print("उदाहरण: /memory bot_architect"); continue
            add_memory(bots, parts[1].strip())
        else:
            print("अमान्य कमांड।")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nबाय!")
    except Exception as exc:
        log.exception("Fatal error")
        print(f"Fatal: {exc}")
        sys.exit(1)
