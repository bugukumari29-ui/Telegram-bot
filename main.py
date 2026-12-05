 import asyncio
"""Entry point. Polling mode locally, webhook mode when WEBHOOK_URL is set."""
import logging

from telegram import BotCommand, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from bot import handlers
from bot.config import settings

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("main")


async def post_init(app: Application):
    """Registers the command list shown in Telegram's menu."""
    await app.bot.set_my_commands(
        [
            BotCommand("start", "Start the bot"),
            BotCommand("help", "Show help"),
            BotCommand("about", "About this bot"),
            BotCommand("ping", "Check if the bot is alive"),
        ]
    )


def main():
    app = Application.builder().token(settings.token).post_init(post_init).build()

    app.add_handler(CommandHandler("start", handlers.start))
    app.add_handler(CommandHandler("help", handlers.help_cmd))
    app.add_handler(CommandHandler("about", handlers.about))
    app.add_handler(CommandHandler("ping", handlers.ping))
    app.add_handler(CommandHandler("stats", handlers.stats))
    app.add_handler(CallbackQueryHandler(handlers.button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.echo))
    app.add_error_handler(handlers.error_handler)

    if settings.webhook_url:
        log.info("Starting in webhook mode: %s", settings.webhook_url)
        app.run_webhook(
            listen="0.0.0.0",
            port=settings.port,
            url_path=settings.token,
            webhook_url=f"{settings.webhook_url}/{settings.token}",
            secret_token=settings.webhook_secret or None,
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True,
        )
    else:
        log.info("Starting in polling mode")
        app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    asyncio.run(main())
