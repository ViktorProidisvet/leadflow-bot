import os

from dotenv import load_dotenv

load_dotenv()


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"{name} не найден. Проверь файл .env")
    return value


BOT_TOKEN: str = _require_env("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

SERVICES = {
    "consult": "Консультация",
    "bot": "Разработка Telegram-бота",
    "parser": "Парсер / Python-скрипт",
}

STATUSES = {
    "new": "🆕 Новая",
    "in_progress": "🔄 В работе",
    "done": "✅ Закрыта",
}
