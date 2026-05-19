import os
from dotenv import load_dotenv
from channels import DEFAULT_CHANNELS

load_dotenv()

class Config:
    TELEGRAM_APP_ID = os.getenv("TELEGRAM_APP_ID")
    TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH")
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    NOTIFY_CHAT_ID = os.getenv("NOTIFY_CHAT_ID")

    channels_env = os.getenv("CHANNELS")
    if channels_env:
        CHANNELS = [ch.strip().lstrip('@') for ch in channels_env.split(',')]
    else:
        # По умолчанию берём фокусный список из channels.py:
        # Python все уровни, junior IT по всем направлениям, AI/vibe-coding.
        CHANNELS = DEFAULT_CHANNELS

    @classmethod
    def validate(cls):
        missing = []
        if not cls.TELEGRAM_APP_ID:
            missing.append("TELEGRAM_APP_ID")
        if not cls.TELEGRAM_API_HASH:
            missing.append("TELEGRAM_API_HASH")
        if not cls.BOT_TOKEN:
            missing.append("BOT_TOKEN")
        if not cls.NOTIFY_CHAT_ID:
            missing.append("NOTIFY_CHAT_ID")

        if missing:
            raise ValueError(f"Отсутствуют обязательные переменные окружения: {', '.join(missing)}")

        try:
            cls.TELEGRAM_APP_ID = int(cls.TELEGRAM_APP_ID)
        except ValueError:
            raise ValueError("TELEGRAM_APP_ID должен быть числом")

        try:
            cls.NOTIFY_CHAT_ID = int(cls.NOTIFY_CHAT_ID)
        except ValueError:
            pass
