import asyncio
import aiohttp
from typing import List

class VacancyNotifier:
    def __init__(self, bot_token: str, notify_chat_id):
        self.bot_token = bot_token
        self.notify_chat_id = notify_chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    async def send_notification(self, channel: str, message_id: int, message_text: str, keywords: List[str],
                                score: int = 0, region: str = None, salary: str = None):
        message_link = f"https://t.me/{channel}/{message_id}"

        text_preview = message_text[:400] + "..." if len(message_text) > 400 else message_text

        # Эмодзи для confidence
        if score >= 25:
            confidence_emoji = "🔥"  # High confidence
        elif score >= 20:
            confidence_emoji = "⭐"  # Medium confidence
        else:
            confidence_emoji = "💡"  # Low confidence

        # Эмодзи для региона
        region_emoji = {
            'cis': '🇷🇺',
            'armenia': '🇦🇲',
            'usa': '🇺🇸',
            'europe': '🇪🇺',
            'global': '🌍'
        }.get(region, '🌐')

        notification = f"""{confidence_emoji} <b>Новая вакансия!</b>

📢 Канал: @{channel}
🎯 Категории: {', '.join(keywords)}
📊 Score: {score}"""

        if region:
            notification += f"\n{region_emoji} Регион: {region.upper()}"

        if salary:
            notification += f"\n💰 Зарплата: {salary}"

        notification += f"""

{text_preview}

🔗 <a href="{message_link}">Открыть вакансию</a>"""

        payload = {
            "chat_id": self.notify_chat_id,
            "text": notification,
            "parse_mode": "HTML",
            "disable_web_page_preview": False
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.api_url, json=payload) as response:
                    if response.status == 200:
                        print(f"✅ Уведомление отправлено: @{channel}/{message_id}")
                    elif response.status == 429:
                        error_text = await response.text()
                        print(f"⏳ Лимит Telegram API: ожидание... ({error_text[:100]})")
                        await asyncio.sleep(2)  # Пауза 2 секунды при лимите
                    else:
                        error_text = await response.text()
                        print(f"❌ Ошибка отправки уведомления: {response.status} - {error_text}")
        except Exception as e:
            print(f"❌ Ошибка при отправке уведомления: {e}")

        # Добавляем небольшую задержку между всеми уведомлениями
        await asyncio.sleep(1)
