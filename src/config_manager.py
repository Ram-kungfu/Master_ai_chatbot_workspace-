"""Config load / save / backup / migrate."""
import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict

from .logger import get_logger
from .validators import validate_bot_id, validate_url, validate_model, validate_env_var

log = get_logger(__name__)

CONFIG_FILE = os.environ.get("CONFIG_FILE", "bots_config.json")
BACKUP_DIR = os.environ.get("BACKUP_DIR", "data/backups")
CONFIG_VERSION = 2

DEFAULT_BOTS: Dict[str, Dict[str, Any]] = {
    "bot_architect": {
        "name": "Bot Architect",
        "domain": "Create Any New Bot",
        "language": "Hindi",
        "provider": "openai_compatible",
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "api_key_env": "OPENROUTER_API_KEY",
        "model": "google/gemini-2.0-flash-001",
        "system_prompt": (
            "तुम एक Master Bot Architect हो। जब यूज़र किसी क्षेत्र के लिए नया चैटबॉट बनाने को कहे, "
            "तो साफ़, सख़्त, व्यावहारिक System Prompt तैयार करो जिसमें भूमिका, नियम, आउटपुट फॉर्मेट "
            "और सावधानियाँ स्पष्ट हों। सिर्फ़ तैयार System Prompt दो।"
        ),
    }
}


def _backup_current() -> None:
    if not os.path.exists(CONFIG_FILE):
        return
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    try:
        shutil.copy2(CONFIG_FILE, os.path.join(BACKUP_DIR, f"bots_config_{ts}.json"))
    except OSError as exc:
        log.warning("Backup failed: %s", exc)


def _migrate(raw: Any) -> Dict[str, Any]:
    """Migrate v1 → v2 shape. v1 was flat dict; v2 wraps in {version, bots}."""
    if isinstance(raw, dict) and "bots" in raw and "version" in raw:
        return raw
    # v1
    return {"version": CONFIG_VERSION, "bots": raw if isinstance(raw, dict) else {}}


def load_bots() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(CONFIG_FILE):
        log.info("Config missing — creating defaults.")
        save_bots(DEFAULT_BOTS)
        return json.loads(json.dumps(DEFAULT_BOTS))

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        log.error("Config corrupt (%s) — backing up & recreating.", exc)
        if os.path.exists(CONFIG_FILE):
            try:
                os.replace(CONFIG_FILE, CONFIG_FILE + ".bak")
            except OSError:
                pass
        save_bots(DEFAULT_BOTS)
        return json.loads(json.dumps(DEFAULT_BOTS))

    migrated = _migrate(raw)
    bots = migrated.get("bots", {})
    if not isinstance(bots, dict):
        bots = {}
    log.info("Loaded %d bots (v%s).", len(bots), migrated.get("version"))
    return bots


def save_bots(bots: Dict[str, Dict[str, Any]]) -> None:
    _backup_current()
    tmp = CONFIG_FILE + ".tmp"
    wrapper = {"version": CONFIG_VERSION, "bots": bots}
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(wrapper, f, ensure_ascii=False, indent=2)
        os.replace(tmp, CONFIG_FILE)
        log.info("Saved %d bots.", len(bots))
    except OSError as exc:
        log.error("Save failed: %s", exc)
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        raise


def validate_bot_cfg(cfg: Dict[str, Any]) -> str | None:
    for err in (
        validate_url(cfg.get("base_url", "")),
        validate_model(cfg.get("model", "")),
        validate_env_var(cfg.get("api_key_env", "")) if cfg.get("provider") != "ollama" else None,
    ):
        if err:
            return err
    if not cfg.get("system_prompt", "").strip():
        return "System prompt खाली नहीं हो सकता।"
    return None
