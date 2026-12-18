import logging
import os
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
    WebAppInfo,
)
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv(
    "WEBAPP_URL",
    "https://corner.ethiodeploy.app"
)

PORT = int(os.getenv("PORT", "8080"))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class WebHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, format, *args):
        logger.info("Web: " + format % args)


def start_web_server():
    server = ThreadingHTTPServer(
        ("0.0.0.0", PORT),
        WebHandler
    )

    logger.info("Web server started on port %s", PORT)
    server.serve_forever()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                text="Открыть Sakyra333_Corner",
                web_app=WebAppInfo(url=WEBAPP_URL),
            )
        ]
    ])

    await update.message.reply_text(
        "Добро пожаловать в Sakyra333_Corner!\n\n"
        "Нажми кнопку ниже, чтобы открыть приложение.",
        reply_markup=keyboard,
    )


async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text(
            "Админ-панель пока не настроена."
        )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN!")

    if not WEBAPP_URL.startswith("https://"):
        raise RuntimeError("WEBAPP_URL должен использовать HTTPS.")

    index_path = os.path.join(BASE_DIR, "index.html")
    if not os.path.isfile(index_path):
        files = os.listdir(BASE_DIR)
        logger.error("index.html не найден. Файлы в %s: %r", BASE_DIR, files)
        html_files = [f for f in files if f.lower().endswith(".html")]
        if not html_files:
            raise RuntimeError("Не найден index.html!")
        import shutil
        shutil.copyfile(os.path.join(BASE_DIR, html_files[0]), index_path)
        logger.warning("Использую %s как index.html", html_files[0])

    web_thread = threading.Thread(
        target=start_web_server,
        daemon=True
    )
    web_thread.start()

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin))

    logger.info("Corner Telegram bot is starting...")
    application.run_polling()


if __name__ == "__main__":
    main()
