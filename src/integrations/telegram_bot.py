"""Telegram bot — routes messages to a selected bot."""
import os
from typing import Set

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application, CommandHandler, ContextTypes, MessageHandler, filters,
)

from ..ai_engine import invoke_ai
from ..config_manager import load_bots
from ..logger import get_logger
from ..security import check_rate_limit

log = get_logger(__name__)

DEFAULT_BOT = os.environ.get("TELEGRAM_DEFAULT_BOT", "bot_architect")
ALLOWED_IDS: Set[int] = {
    int(x) for x in os.environ.get("TELEGRAM_ALLOWED_USER_IDS", "").split(",") if x.strip().isdigit()
}

_user_bot: dict[int, str] = {}


def _is_allowed(uid: int) -> bool:
    if not ALLOWED_IDS:
        return True  # open bot if no allowlist configured
    return uid in ALLOWED_IDS


async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ Unauthorized.")
        return
    bots = load_bots()
    lines = ["🤖 *Master AI Workspace*",
             "",
             "उपलब्ध bots:"]
    for bid, cfg in bots.items():
        lines.append(f"• `{bid}` — {cfg['name']}")
    lines += ["", "उपयोग: `/use <bot_id>` फिर message भेजें।", "/list, /use, /help"]
    await update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)


async def cmd_list(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_allowed(update.effective_user.id):
        return
    bots = load_bots()
    if not bots:
        await update.message.reply_text("कोई bot नहीं।")
        return
    txt = "\n".join(f"• `{bid}` — {cfg['name']}" for bid, cfg in bots.items())
    await update.message.reply_text(txt, parse_mode=ParseMode.MARKDOWN)


async def cmd_use(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_allowed(update.effective_user.id):
        return
    if not ctx.args:
        await update.message.reply_text("उदाहरण: /use bot_architect")
        return
    bid = ctx.args[0].strip()
    bots = load_bots()
    if bid not in bots:
        await update.message.reply_text(f"❌ '{bid}' नहीं मिला। /list देखें।")
        return
    _user_bot[update.effective_user.id] = bid
    await update.message.reply_text(f"✅ अब '{bid}' ({bots[bid]['name']}) active है।")


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "/start — intro\n/list — bots\n/use <id> — bot चुनें\n/help — यह मदद"
    )


async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    uid = update.effective_user.id
    if not _is_allowed(uid):
        await update.message.reply_text("⛔ Unauthorized.")
        return
    if not check_rate_limit(f"tg:{uid}"):
        await update.message.reply_text("⏳ Rate limit. कुछ देर बाद try करें।")
        return

    bot_id = _user_bot.get(uid, DEFAULT_BOT)
    bots = load_bots()
    if bot_id not in bots:
        await update.message.reply_text(f"❌ Bot '{bot_id}' नहीं मिला। /use से चुनें।")
        return
    await update.message.chat.send_action("typing")
    reply = invoke_ai(bots[bot_id], update.message.text, bot_id=bot_id)
    # Split long replies (Telegram limit 4096)
    for chunk in [reply[i:i + 4000] for i in range(0, len(reply), 4000)] or ["[खाली]"]:
        await update.message.reply_text(chunk)


def run() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN env var missing.")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("list", cmd_list))
    app.add_handler(CommandHandler("use", cmd_use))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    log.info("Telegram bot polling started.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    run()
