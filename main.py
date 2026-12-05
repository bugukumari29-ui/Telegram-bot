"""Entry point. Local: polling | Hosting: webhook (WEBHOOK_URL set ho to)."""
import logging

from telegram import BotCommand, Update
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters,
)

from bot import handlers
from bot.config import settings

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("main")


async def post_init(app: Application):
    await app.bot.set_my_commands(
        [
            BotCommand("start", "Bot shuru karein"),
            BotCommand("help", "Madad"),
            BotCommand("about", "Bot ke baare me"),
            BotCommand("ping", "Alive check"),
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
        log.info("Webhook mode: %s", settings.webhook_url)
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
        log.info("Polling mode")
        app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
