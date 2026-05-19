import asyncio
import signal
import sys
import io
from config import Config
from database import init_db
from parser import VacancyParser
from notifier import VacancyNotifier

# Исправление кодировки для Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def signal_handler(sig, frame):
    print("\n\n🛑 Получен сигнал остановки. Завершаю работу...")
    sys.exit(0)

async def main():
    print("=" * 60)
    print("🤖 Telegram Job Vacancy Parser")
    print("=" * 60)
    print()

    try:
        print("🔍 Проверка конфигурации...")
        Config.validate()
        print("✅ Конфигурация загружена")
    except ValueError as e:
        print(f"❌ Ошибка конфигурации: {e}")
        print("\n📝 Создайте файл .env и заполните все обязательные поля")
        return

    print("🔍 Инициализация базы данных...")
    init_db()

    notifier = VacancyNotifier(Config.BOT_TOKEN, Config.NOTIFY_CHAT_ID)

    from database import get_total_statistics
    stats = get_total_statistics()
    print(f"\n📊 Статистика:")
    print(f"   Обработано сообщений: {stats['total_processed']}")
    print(f"   Найдено вакансий: {stats['total_matched']}")
    print(f"   За последние 24ч: {stats['last_24h']}")
    print(f"   За последние 7 дней: {stats['last_7d']}\n")

    parser = VacancyParser(
        Config.TELEGRAM_APP_ID,
        Config.TELEGRAM_API_HASH,
        Config.CHANNELS,
        notifier
    )

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    parser_started = False
    try:
        await parser.start()
        parser_started = True

        print(f"\n📋 Парсинг {len(Config.CHANNELS)} каналов:")
        for i, channel in enumerate(Config.CHANNELS, 1):
            print(f"  {i}. @{channel}")
        print()

        # Один запуск — парсим все каналы и выходим
        await parser.parse_all_channels(limit=100)

    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if parser_started:
            await parser.stop()
        print("👋 Парсинг завершён. Программа закрыта.")

if __name__ == "__main__":
    asyncio.run(main())
