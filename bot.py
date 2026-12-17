import logging
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://corner.ethiodeploy.xyz")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a button that opens the Corner Mini App inside Telegram."""
    if not update.message:
        return

    keyboard = InlineKeyboardMarkup(
        [[
            InlineKeyboardButton(
                text="Открыть Corner",
                web_app=WebAppInfo(url=WEBAPP_URL),
            )
        ]]
    )

    await update.message.reply_text(
        "Добро пожаловать в Corner!\n\nНажми кнопку ниже, чтобы открыть приложение.",
        reply_markup=keyboard,
    )


async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin command is intentionally left unimplemented for now."""
    if update.message:
        await update.message.reply_text("Админ-панель пока не настроена.")


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError(
            "Не задана переменная окружения BOT_TOKEN. "
            "Добавь токен бота в Environment Variables."
        )

    if not WEBAPP_URL.startswith("https://"):
        raise RuntimeError("WEBAPP_URL должен быть публичным HTTPS-адресом.")

    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin))

    logger.info("Corner Telegram bot is starting...")
    application.run_polling()


if __name__ == "__main__":
    main()
