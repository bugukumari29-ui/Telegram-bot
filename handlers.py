"""All command, button and message handlers."""
import html
import logging
import time
import traceback
from functools import wraps

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from .config import settings

log = logging.getLogger(__name__)
STARTED_AT = time.time()


# ---------- Decorators ----------
def admin_only(func):
    """Restrict a handler to users listed in ADMIN_IDS."""

    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user is None or user.id not in settings.admin_ids:
            await update.effective_message.reply_text("⛔ This command is for admins only.")
            return
        return await func(update, context)

    return wrapper


# ---------- Keyboards ----------
def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("ℹ️ About", callback_data="about"),
                InlineKeyboardButton("🆘 Help", callback_data="help"),
            ],
            [InlineKeyboardButton("🌐 Website", url="https://core.telegram.org/bots")],
        ]
    )


HELP_TEXT = (
    "<b>Available commands</b>\n"
    "/start - Start the bot\n"
    "/help - Show this help\n"
    "/about - About this bot\n"
    "/ping - Check if the bot is alive\n"
    "/stats - (Admin) uptime and users"
)
ABOUT_TEXT = "🤖 <b>My Pro Bot</b>\nBuilt with Python and python-telegram-bot."


# ---------- Commands ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    context.bot_data.setdefault("users", set()).add(user.id)
    await update.message.reply_text(
        f"Hello <b>{html.escape(user.first_name)}</b>! 👋\nChoose an option from the menu below.",
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, parse_mode=ParseMode.HTML)


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ABOUT_TEXT, parse_mode=ParseMode.HTML)


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    t0 = time.perf_counter()
    msg = await update.message.reply_text("🏓 Pong...")
    ms = (time.perf_counter() - t0) * 1000
    await msg.edit_text(f"🏓 Pong! <code>{ms:.0f} ms</code>", parse_mode=ParseMode.HTML)


@admin_only
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    up = int(time.time() - STARTED_AT)
    h, rem = divmod(up, 3600)
    m, s = divmod(rem, 60)
    users = len(context.bot_data.get("users", set()))
    await update.message.reply_text(
        f"📊 <b>Stats</b>\nUptime: {h}h {m}m {s}s\nUsers (this session): {users}",
        parse_mode=ParseMode.HTML,
    )


# ---------- Buttons ----------
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    text = {"about": ABOUT_TEXT, "help": HELP_TEXT}.get(query.data, "Unknown option")
    await query.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=main_menu())


# ---------- Plain text ----------
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Put your real logic here (AI reply, search, database lookup, etc.)
    await update.message.reply_text(f"You said: {update.message.text}")


# ---------- Errors ----------
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    log.error("Unhandled exception:", exc_info=context.error)
    tb = "".join(traceback.format_exception(None, context.error, context.error.__traceback__))
    for admin in settings.admin_ids:
        try:
            await context.bot.send_message(
                admin,
                f"⚠️ <b>Bot error</b>\n<pre>{html.escape(tb[-3000:])}</pre>",
                parse_mode=ParseMode.HTML,
            )
        except Exception:
            pass
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text("Something went wrong 😕 Please try again later.")
