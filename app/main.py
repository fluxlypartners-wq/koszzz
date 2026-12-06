
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)
from app.providers.sofascore import SofaScore

from dotenv import load_dotenv
import os

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sofascore = SofaScore()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏀 Basketball Injury Intelligence\n\n"
        "/games - dzisiejsze mecze\n"
        "/health - status bota\n"
    )


async def games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔎 Pobieram terminarz SofaScore...")

    try:
        results = await sofascore.get_games()

        if not results:
            await update.message.reply_text(
                "Brak dostępnych meczów w dzisiejszym terminarzu."
            )
            return

        for i in range(0, len(results), 10):
            batch = results[i:i + 10]
            message = "🏀 DZISIEJSZE MECZE\n\n"

            for game in batch:
                message += (
                    f"🏆 {game['tournament']}\n"
                    f"🏠 {game['home']} — {game['away']}\n"
                    f"📌 {game['status']}\n"
                    f"🆔 {game['id']}\n\n"
                )

            await update.message.reply_text(message)

    except Exception as error:
        logger.exception("SofaScore error")
        await update.message.reply_text(
            f"❌ Błąd pobierania danych: {error}"
        )


async def health(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🟢 Bot działa.\n"
        "Źródło: SofaScore\n"
        "Funkcja: terminarz i dane meczowe."
    )


def main():
    if not TOKEN:
        raise RuntimeError("Brak TELEGRAM_BOT_TOKEN w zmiennych środowiskowych")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("games", games))
    app.add_handler(CommandHandler("health", health))

    app.run_polling()


if __name__ == "__main__":
    main()
