from pyrogram import Client
from pyrogram.errors import (
    FloodWait, ChannelPrivate, UsernameNotOccupied,
    ChatAdminRequired, UserBannedInChannel, ChannelInvalid,
    PeerIdInvalid, UsernameInvalid, ChatForbidden
)
import asyncio
import random
from typing import List, Dict, Set
from database import is_message_processed, mark_message_processed, save_matched_vacancy
from matcher import match_vacancy_detailed, extract_salary
from notifier import VacancyNotifier


class VacancyParser:
    def __init__(self, app_id: int, api_hash: str, channels: List[str], notifier: VacancyNotifier):
        import os
        session_name = "vacancy_parser"
        session_path = os.path.join(os.getcwd(), session_name)
        self.app = Client(session_path, api_id=app_id, api_hash=api_hash, workdir=os.getcwd())
        self.channels = channels
        self.notifier = notifier

        # Anti-ban настройки
        self.flood_wait_count = 0      # Общий счётчик FloodWait за сессию
        self.consecutive_flood = 0     # Подряд идущих FloodWait — главный сигнал опасности
        self.base_delay = 4.0          # Базовая задержка между каналами (сек)
        self.max_delay = 90.0          # Максимальная задержка

        # Статистика каналов — накапливается между запусками parse_all_channels
        self.dead_channels: Set[str] = set()      # Не существуют — пропускаем навсегда
        self.private_channels: Set[str] = set()   # Приватные/недоступные
        self.error_channels: Dict[str, int] = {}  # Канал -> кол-во ошибок подряд

    # ──────────────────────────────────────────────────────────────────────────
    async def start(self):
        print("🔄 Запуск Pyrogram клиента...")
        print("💡 Если первый запуск — введите номер телефона и код из Telegram")
        try:
            await asyncio.wait_for(self.app.start(), timeout=300.0)
            print("✅ Pyrogram клиент запущен")
        except asyncio.TimeoutError:
            print("❌ Таймаут авторизации")
            raise
        except Exception as e:
            print(f"❌ Ошибка запуска Pyrogram: {e}")
            raise

    async def stop(self):
        try:
            if self.app.is_connected:
                await self.app.stop()
                print("🛑 Pyrogram клиент остановлен")
        except (ConnectionError, AttributeError):
            pass

    # ──────────────────────────────────────────────────────────────────────────
    def _get_message_text(self, message) -> str:
        """Берём текст из message.text ИЛИ message.caption (посты с фото/видео)."""
        if message.text:
            return message.text
        if message.caption:
            return message.caption
        return ""

    # ──────────────────────────────────────────────────────────────────────────
    async def parse_channel(self, channel_username: str, limit: int = 100) -> int:
        # Пропускаем заведомо мёртвые каналы
        if channel_username in self.dead_channels:
            return 0

        # Пропускаем каналы с 5+ ошибками подряд
        if self.error_channels.get(channel_username, 0) >= 5:
            return 0

        try:
            print(f"🔍 @{channel_username}...")

            messages_count = 0
            new_messages = 0
            matched_count = 0
            old_streak = 0  # Счётчик подряд идущих старых постов

            from datetime import datetime, timezone, timedelta
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=14)  # 14 дней

            # Человекоподобная пауза перед запросом
            await asyncio.sleep(random.uniform(0.3, 1.5))

            async for message in self.app.get_chat_history(channel_username, limit=limit):
                messages_count += 1

                text = self._get_message_text(message)

                # Пропускаем пустые и слишком короткие сообщения (< 30 символов)
                if not text or len(text.strip()) < 30:
                    continue

                # Дата сообщения
                message_date = message.date
                if message_date.tzinfo is None:
                    message_date = message_date.replace(tzinfo=timezone.utc)

                # История идёт от новых к старым — если попали в старые, прекращаем
                if message_date < cutoff_date:
                    old_streak += 1
                    if old_streak >= 5:
                        break  # 5 подряд старых постов — дальше точно нет свежего
                    continue
                else:
                    old_streak = 0  # Сброс если снова свежий пост

                if is_message_processed(channel_username, message.id):
                    continue

                new_messages += 1

                # Адаптивный порог: короткий пост → ниже порог
                min_score = 8 if len(text) < 200 else 10

                match_result = match_vacancy_detailed(text, min_score=min_score)

                if match_result:
                    matched_count += 1
                    score      = match_result['score']
                    categories = match_result['categories']
                    region     = match_result['region'] or 'unknown'
                    confidence = match_result['confidence']
                    salary     = extract_salary(text)

                    print(f"  ✨ Вакансия [{message.id}] score={score} {confidence} "
                          f"| {', '.join(categories)}"
                          + (f" | 💰 {salary}" if salary else ""))

                    await self.notifier.send_notification(
                        channel_username,
                        message.id,
                        text,
                        categories,
                        score=score,
                        region=region,
                        salary=salary
                    )
                    save_matched_vacancy(channel_username, message.id, text, categories)

                mark_message_processed(channel_username, message.id, text)

            status = f"просмотрено={messages_count} новых={new_messages} найдено={matched_count}"
            print(f"  ✅ @{channel_username}: {status}")

            # Успех — сбрасываем счётчики ошибок
            self.error_channels.pop(channel_username, None)
            if self.consecutive_flood > 0:
                self.consecutive_flood = max(0, self.consecutive_flood - 1)
            if self.flood_wait_count > 0:
                self.flood_wait_count = max(0, self.flood_wait_count - 1)

            return matched_count

        # ── Канал не существует ────────────────────────────────────────────
        except (UsernameNotOccupied, UsernameInvalid, ChannelInvalid, PeerIdInvalid):
            print(f"  💀 @{channel_username} — не существует, добавлен в чёрный список")
            self.dead_channels.add(channel_username)
            return 0

        # ── Приватный / недоступный ────────────────────────────────────────
        except (ChannelPrivate, ChatAdminRequired, UserBannedInChannel, ChatForbidden):
            print(f"  🔒 @{channel_username} — приватный или недоступен")
            self.private_channels.add(channel_username)
            return 0

        # ── FloodWait — сигнал анти-бана ──────────────────────────────────
        except FloodWait as e:
            self.flood_wait_count += 1
            self.consecutive_flood += 1

            wait_time = e.value + random.uniform(3, 8)

            print(f"  ⏳ FloodWait {wait_time:.0f}с для @{channel_username} "
                  f"(подряд: {self.consecutive_flood}, всего: {self.flood_wait_count})")

            if self.consecutive_flood >= 5:
                # Критично — Telegram нас тормозит, нужна большая пауза
                big_pause = 300 + random.uniform(30, 90)  # 5–6 минут
                print(f"  🚨 {self.consecutive_flood} FloodWait подряд! "
                      f"Большая пауза {big_pause:.0f}с ...")
                await asyncio.sleep(big_pause)
                self.consecutive_flood = 0
                # Увеличиваем базовую задержку (максимум max_delay)
                self.base_delay = min(self.base_delay * 1.5, self.max_delay)
                print(f"  ⚙️  Базовая задержка → {self.base_delay:.1f}с")
            else:
                await asyncio.sleep(wait_time)

            return 0

        # ── Pyrogram: Chat not found in users/chats dict (временная) ──────
        except KeyError as e:
            print(f"  ⚠️ @{channel_username} KeyError: {e} (временная ошибка)")
            self.error_channels[channel_username] = \
                self.error_channels.get(channel_username, 0) + 1
            return 0

        # ── Всё остальное ──────────────────────────────────────────────────
        except Exception as e:
            err_str = str(e).lower()
            if any(x in err_str for x in ['not found', 'invalid', 'does not exist', 'no username']):
                print(f"  💀 @{channel_username} — недоступен навсегда: {e}")
                self.dead_channels.add(channel_username)
            else:
                print(f"  ❌ @{channel_username}: {type(e).__name__}: {e}")
                self.error_channels[channel_username] = \
                    self.error_channels.get(channel_username, 0) + 1
            return 0

    # ──────────────────────────────────────────────────────────────────────────
    async def parse_all_channels(self, limit: int = 100):
        # Убираем из очереди заведомо мёртвые и многоошибочные
        active = [
            ch for ch in self.channels
            if ch not in self.dead_channels
            and self.error_channels.get(ch, 0) < 5
        ]
        skipped_count = len(self.channels) - len(active)

        print(f"\n🚀 Парсинг {len(active)} каналов"
              + (f" (пропущено {skipped_count} мёртвых/недоступных)" if skipped_count else "")
              + "\n")

        total_matched = 0
        attempted = 0

        random.shuffle(active)  # Перемешиваем для равномерной нагрузки

        for i, channel in enumerate(active, 1):
            # Двойная проверка (мог попасть в dead_channels во время цикла)
            if channel in self.dead_channels:
                continue

            print(f"📦 [{i}/{len(active)}] @{channel}")
            attempted += 1

            result = await self.parse_channel(channel, limit)
            total_matched += result

            # ── Адаптивная задержка ────────────────────────────────────────
            if i < len(active):
                delay = self.base_delay + random.uniform(1, 5)

                # Плановая пауза каждые 15 каналов
                if i % 15 == 0:
                    extra = random.uniform(25, 50)
                    delay += extra
                    print(f"  ⏸️  Плановая пауза после {i} каналов (+{extra:.0f}с)...")

                # Если недавно были FloodWait — добавляем ещё
                if self.consecutive_flood >= 2:
                    flood_extra = self.consecutive_flood * 6
                    delay += flood_extra

                print(f"  ⏳ Пауза {delay:.1f}с")
                await asyncio.sleep(delay)

        # ── Итоговый отчёт ────────────────────────────────────────────────
        print("\n" + "=" * 60)
        print(f"✅ Парсинг завершён!")
        print(f"📊 Найдено вакансий:      {total_matched}")
        print(f"🔍 Обработано каналов:    {attempted}")
        print(f"💀 Мёртвых каналов:       {len(self.dead_channels)}")
        print(f"🔒 Приватных каналов:     {len(self.private_channels)}")
        print(f"⚠️  FloodWait за сессию:   {self.flood_wait_count}")
        print(f"⚙️  Текущая задержка:      {self.base_delay:.1f}с")
        print(f"🕐 Время: {self._get_current_time()}")
        print("=" * 60)

        if self.dead_channels:
            print(f"\n💀 Несуществующие каналы ({len(self.dead_channels)}) — удалите из channels.py:")
            for ch in sorted(self.dead_channels):
                print(f"   ✗ {ch}")

        if self.private_channels:
            print(f"\n🔒 Приватные/недоступные ({len(self.private_channels)}):")
            for ch in sorted(self.private_channels):
                print(f"   ✗ {ch}")

        print()

    # ──────────────────────────────────────────────────────────────────────────
    def _get_current_time(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S %d.%m.%Y")
