"""Reusable input validators."""
import re
from typing import Optional

BOT_ID_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]{2,49}$")
URL_RE = re.compile(r"^https?://[^\s]+$")
ENV_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")


def validate_bot_id(bot_id: str) -> Optional[str]:
    if not bot_id:
        return "Bot ID खाली नहीं हो सकती।"
    if not BOT_ID_RE.match(bot_id):
        return "Bot ID: अंग्रेज़ी अक्षर से शुरू, 3–50 chars, [A-Za-z0-9_]."
    return None


def validate_url(url: str) -> Optional[str]:
    if not url:
        return "Base URL खाली है।"
    if not URL_RE.match(url):
        return "Base URL http(s):// से शुरू हो।"
    return None


def validate_model(model: str) -> Optional[str]:
    return "Model नाम खाली है।" if not (model and model.strip()) else None


def validate_env_var(name: str) -> Optional[str]:
    if not name:
        return "API key env var खाली है।"
    if not ENV_RE.match(name):
        return "Env var UPPER_SNAKE_CASE में हो (जैसे GEMINI_API_KEY)।"
    return None
