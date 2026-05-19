import sqlite3
from datetime import datetime
from typing import Optional, List

DB_NAME = "vacancies.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS processed_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_username TEXT,
            message_id INTEGER,
            message_text TEXT,
            processed_at TIMESTAMP,
            UNIQUE(channel_username, message_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matched_vacancies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_username TEXT,
            message_id INTEGER,
            message_text TEXT,
            matched_keywords TEXT,
            notified_at TIMESTAMP
        )
    """)

    # Создаем индексы для оптимизации запросов
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_channel_message ON processed_messages(channel_username, message_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_processed_at ON processed_messages(processed_at)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_matched_notified ON matched_vacancies(notified_at)")

    conn.commit()
    conn.close()
    print("✅ База данных инициализирована")

def is_message_processed(channel: str, message_id: int) -> bool:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT 1 FROM processed_messages WHERE channel_username = ? AND message_id = ?",
        (channel, message_id)
    )

    result = cursor.fetchone()
    conn.close()

    return result is not None

def mark_message_processed(channel: str, message_id: int, text: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO processed_messages (channel_username, message_id, message_text, processed_at) VALUES (?, ?, ?, ?)",
            (channel, message_id, text, datetime.now())
        )
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    finally:
        conn.close()

def save_matched_vacancy(channel: str, message_id: int, text: str, keywords: List[str]):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO matched_vacancies (channel_username, message_id, message_text, matched_keywords, notified_at) VALUES (?, ?, ?, ?, ?)",
        (channel, message_id, text, ", ".join(keywords), datetime.now())
    )

    conn.commit()
    conn.close()


def get_channel_statistics(days: int = 7):
    """Получить статистику по каналам за последние N дней"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            channel_username,
            COUNT(*) as total_vacancies
        FROM matched_vacancies
        WHERE notified_at >= datetime('now', '-' || ? || ' days')
        GROUP BY channel_username
        ORDER BY total_vacancies DESC
    """, (days,))

    results = cursor.fetchall()
    conn.close()
    return results


def get_total_statistics():
    """Получить общую статистику"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Всего обработано сообщений
    cursor.execute("SELECT COUNT(*) FROM processed_messages")
    total_processed = cursor.fetchone()[0]

    # Всего найдено вакансий
    cursor.execute("SELECT COUNT(*) FROM matched_vacancies")
    total_matched = cursor.fetchone()[0]

    # Вакансий за последние 24 часа
    cursor.execute("""
        SELECT COUNT(*) FROM matched_vacancies
        WHERE notified_at >= datetime('now', '-1 day')
    """)
    last_24h = cursor.fetchone()[0]

    # Вакансий за последние 7 дней
    cursor.execute("""
        SELECT COUNT(*) FROM matched_vacancies
        WHERE notified_at >= datetime('now', '-7 days')
    """)
    last_7d = cursor.fetchone()[0]

    conn.close()

    return {
        'total_processed': total_processed,
        'total_matched': total_matched,
        'last_24h': last_24h,
        'last_7d': last_7d
    }
