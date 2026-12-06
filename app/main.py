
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

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)

sofascore = SofaScore()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏀 Basketball Injury Intelligence\n\n"
        "/games - dzisiejsze mecze\n"
        "/health - status bota\n"
    )


async def games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔎 Sprawdzam dostępność terminarza..."
    )

    try:
        results = await sofascore.get_games()

        if not results:
            await update.message.reply_text(
                "ℹ️ Źródło odpowiedziało poprawnie, "
                "ale nie zwróciło meczów na dzisiaj."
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

    except SofaScoreUnavailable as error:
        logger.warning("SofaScore unavailable: %s", error)

        await update.message.reply_text(
            "⚠️ SofaScore jest obecnie niedostępne.\n\n"
            "Nie udało się pobrać terminarza. "
            "To nie oznacza, że nie ma dzisiejszych meczów.\n"
            "Spróbuj ponownie później."
        )

    except Exception:
        logger.exception("Unexpected games error")

        await update.message.reply_text(
            "❌ Wystąpił nieoczekiwany błąd bota. "
            "Sprawdź logi hostingu."
        )


async def health(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🟢 Bot działa.\n"
        "🤖 Telegram: aktywny\n"
        "📡 SofaScore: dostępność sprawdzana przy /games\n"
        "🏀 Moduł: terminarz meczów\n"
        "⚠️ Dane o kontuzjach: jeszcze nieaktywne"
    )


async def shutdown(application: Application):
    await sofascore.close()


def main():
    if not TOKEN:
        raise RuntimeError(
            "Brak TELEGRAM_BOT_TOKEN w zmiennych środowiskowych"
        )

    app = Application.builder().token(TOKEN).post_shutdown(shutdown).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("games", games))
    app.add_handler(CommandHandler("health", health))

    app.run_polling()


if __name__ == "__main__":
    main()
