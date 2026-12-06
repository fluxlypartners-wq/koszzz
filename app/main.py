
import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from app.providers.sofascore import (
    SofaScore,
    SofaScoreUnavailable,
)
from app.providers.espn import ESPN

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)

sofascore = SofaScore()
espn = ESPN()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏀 Basketball Injury Intelligence\n\n"
        "/games - dzisiejsze mecze\n"
        "/health - status bota\n"
    )


async def games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔎 Pobieram terminarz...")

    results = []
    source = None

    try:
        results = await sofascore.get_games()
        if results:
            source = "SofaScore"

    except Exception as error:
        logger.warning("SofaScore unavailable: %s", error)

    if not results:
        try:
            results = await espn.get_games()
            if results:
                source = "ESPN"

        except Exception as error:
            logger.exception("ESPN unavailable: %s", error)

    if not results:
        await update.message.reply_text(
            "❌ Nie udało się pobrać terminarza.\n\n"
            "SofaScore i ESPN są obecnie niedostępne "
            "albo nie zwróciły danych."
        )
        return

    await update.message.reply_text(
        f"✅ Pobrano mecze ze źródła: {source}"
    )

    for i in range(0, len(results), 10):
        batch = results[i:i + 10]
        message = "🏀 TERMINARZ MECZÓW\n\n"

        for game in batch:
            message += (
                f"🏆 {game['tournament']}\n"
                f"🏠 {game['home']} — {game['away']}\n"
                f"📌 {game['status']}\n"
                f"🆔 {game['id']}\n\n"
            )

        await update.message.reply_text(message)


async def health(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🟢 Bot działa.\n"
        "📡 Źródła: SofaScore + ESPN NBA\n"
        "🏀 Funkcja: terminarz meczów\n"
        "⚠️ Moduł kontuzji: jeszcze nieaktywny"
    )


async def shutdown(application: Application):
    await sofascore.close()
    await espn.close()


def main():
    if not TOKEN:
        raise RuntimeError(
            "Brak TELEGRAM_BOT_TOKEN w zmiennych środowiskowych"
        )

    app = (
        Application.builder()
        .token(TOKEN)
        .post_shutdown(shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("games", games))
    app.add_handler(CommandHandler("health", health))

    app.run_polling()


if __name__ == "__main__":
    main()
