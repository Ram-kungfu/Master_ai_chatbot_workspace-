"""WhatsApp webhook via Twilio (Flask-free: exposes functions for FastAPI)."""
import os
from typing import Dict

from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse

from ..ai_engine import invoke_ai
from ..config_manager import load_bots
from ..logger import get_logger

log = get_logger(__name__)

DEFAULT_BOT = os.environ.get("WHATSAPP_DEFAULT_BOT", "bot_architect")


def _client() -> Client:
    sid = os.environ.get("TWILIO_ACCOUNT_SID", "")
    tok = os.environ.get("TWILIO_AUTH_TOKEN", "")
    if not sid or not tok:
        raise RuntimeError("Twilio credentials missing.")
    return Client(sid, tok)


def build_reply(from_number: str, body: str) -> str:
    """Handle an inbound WhatsApp message → return reply text."""
    bots = load_bots()
    bot_id = DEFAULT_BOT
    if bot_id not in bots:
        return "कोई bot configured नहीं है।"
    log.info("WA from %s → bot=%s", from_number, bot_id)
    return invoke_ai(bots[bot_id], body, bot_id=bot_id)


def twiml_response(reply: str) -> str:
    resp = MessagingResponse()
    resp.message(reply[:1600])  # WhatsApp limit
    return str(resp)


def send_outbound(to_number: str, body: str) -> str:
    """Programmatic outbound message."""
    from_number = os.environ.get("TWILIO_WHATSAPP_FROM", "")
    if not from_number:
        raise RuntimeError("TWILIO_WHATSAPP_FROM missing.")
    msg = _client().messages.create(
        from_=from_number, to=to_number, body=body[:1600]
    )
    return msg.sid
