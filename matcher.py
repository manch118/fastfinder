from typing import List, Optional, Dict, Tuple
import re

# Ключевые слова с весами (чем выше вес, тем важнее для точности)
KEYWORDS = {
    'Python': {
        'weight': 10,
        'keywords': ['python', 'питон', 'пайтон', 'пайтхон', 'django', 'flask', 'fastapi']
    },
    'FastAPI': {
        'weight': 8,
        'keywords': ['fastapi', 'fast api', 'фастапи', 'фаст апи']
    },
    'Backend': {
        'weight': 9,
        'keywords': ['backend', 'бэкенд', 'бекенд', 'back-end', 'бэк-энд', 'бекэнд', 'server-side', 'api developer']
    },
    'Frontend': {
        'weight': 9,
        'keywords': ['frontend', 'фронтенд', 'front-end', 'фронт-энд', 'фронт', 'react', 'vue', 'angular', 'next.js', 'nuxt', 'svelte']
    },
    'Fullstack': {
        'weight': 9,
        'keywords': ['fullstack', 'full stack', 'full-stack', 'фулстек', 'фуллстек']
    },
    'JavaScript': {
        'weight': 9,
        'keywords': ['javascript', 'js ', ' js,', 'typescript', 'ts ', ' ts,', 'node.js', 'nodejs', 'node ']
    },
    'Go': {
        'weight': 9,
        'keywords': ['golang', 'go lang', 'go developer', ' go ', 'go,']
    },
    'Rust': {
        'weight': 8,
        'keywords': ['rust', 'раст']
    },
    'Java': {
        'weight': 8,
        'keywords': ['java ', 'java,', 'java/', 'spring', 'kotlin']
    },
    'PHP': {
        'weight': 8,
        'keywords': ['php', 'laravel', 'symfony', 'пхп']
    },
    'AI Coder': {
        'weight': 7,
        'keywords': [
            'cursor', 'windsurf', 'copilot', 'github copilot', 'claude',
            'chatgpt', 'gpt', 'ai coder', 'ai coding', 'ai assistant',
            'ai agent', 'vibe coder', 'vib coder', 'vibe coding',
            'вайб кодер', 'вайбкодер', 'вайб-кодер', 'вайб кодинг',
            'виб кодер', 'v0', 'bolt', 'replit', 'lovable', 'openai',
            'llm'
        ]
    },
    'DevOps': {
        'weight': 8,
        'keywords': ['devops', 'деопс', 'kubernetes', 'k8s', 'docker', 'terraform', 'ansible', 'ci/cd', 'jenkins']
    },
    'Cloud': {
        'weight': 7,
        'keywords': ['aws', 'azure', 'gcp', 'google cloud', 'cloud engineer', 'облако', 'облачн']
    },
    'QA': {
        'weight': 8,
        'keywords': ['qa ', 'qa,', 'qa/', 'тестировщик', 'тестер', 'tester', 'quality assurance', 'автотест', 'autotest', 'test engineer', 'qa engineer']
    },
    'Mobile': {
        'weight': 8,
        'keywords': ['ios', 'android', 'react native', 'flutter', 'swift', 'мобильн']
    },
    'Data Science': {
        'weight': 8,
        'keywords': ['data scientist', 'data science', 'machine learning', 'ml engineer', 'ai engineer', 'data engineer']
    },
    'Blockchain': {
        'weight': 7,
        'keywords': ['blockchain', 'web3', 'solidity', 'smart contract', 'crypto', 'блокчейн']
    },
    'Junior': {
        'weight': 5,
        'keywords': ['junior', 'джуниор', 'джун', 'младший', 'entry level', 'entry-level', 'trainee', 'стажер']
    },
    'Middle': {
        'weight': 6,
        'keywords': ['middle', 'мидл', 'средний']
    },
    'Senior': {
        'weight': 7,
        'keywords': ['senior', 'сеньор', 'старший', 'lead', 'principal']
    },
    'Remote': {
        'weight': 6,
        'keywords': ['remote', 'удаленно', 'удаленка', 'remotely', 'work from home', 'wfh', 'дистанционно']
    },
    'Telegram': {
        'weight': 7,
        'keywords': ['telegram bot', 'телеграм бот', 'telegram', 'телеграм', 'mini app', 'tg bot', 'aiogram', 'pyrogram', 'telethon']
    },
    'Automation': {
        'weight': 6,
        'keywords': ['automation', 'automate', 'automation', 'автоматизац', 'n8n', 'zapier', 'make.com', 'make ']
    }
}

# Сильные индикаторы вакансии (обязательны для высокой точности)
STRONG_VACANCY_INDICATORS = [
    'вакансия', 'vacancy', 'hiring', 'looking for', 'we are hiring',
    'ищем', 'требуется', 'нужен', 'нужна', 'открыта вакансия',
    'join our team', 'join us', 'we need', 'position open',
    'hiring now', 'apply now', 'срочно требуется',
    'open position', 'job opening', 'job opportunity', 'работа ', 'работа в',
    'вакансія', 'работаем', 'приглашаем', 'в команду', 'найм',
    'требуем', 'нужны', 'позиция', 'вакансия открыта',
    'требуется специалист', 'требуется разработчик', 'job offer',
    'требуется в офис', 'удаленная работа', 'вакансия senior',
    'вакансия middle', 'вакансия junior', 'ищем разработчика',
    'developer', 'engineer', 'разработчик', 'инженер'
]

# Слабые индикаторы (дополнительные)
WEAK_VACANCY_INDICATORS = [
    'разработчик', 'developer', 'engineer', 'specialist', 'программист',
    'job', 'position', 'role', 'opening', 'opportunity', 'career',
    'employment', 'recruit', 'команда', 'проект', 'salary', 'зарплата',
    'от', 'до', '$', '€', '₽', 'usd', 'eur', 'rub',
    'инженер', 'designer', 'дизайнер', 'аналитик', 'manager', 'менеджер',
    'tech', 'it ', 'it,', 'tech team', 'engineering', 'product'
]

# Исключения - НЕ вакансии
EXCLUDE_KEYWORDS = [
    # Обучение
    'курс', 'обучение', 'course', 'training', 'учеб', 'школа', 'обучаю',
    'вебинар', 'webinar', 'лекция', 'lecture', 'семинар', 'workshop',

    # Крипто-скам
    'usdt', 'buying usdt', 'buy usdt', 'sell usdt', 'покупаю usdt', 'продаю usdt',
    'высокая цена', 'high price', 'выше рынка', 'above market',
    'p2p', 'обмен крипт', 'crypto exchange', 'обменник', 'exchanger',
    'отмывание', 'laundering', 'обналичка', 'cash out',

    # Мошенничество
    'инвестиц', 'investment', 'invest', 'вложени', 'заработок без',
    'пассивный доход', 'passive income', 'легкие деньги', 'easy money',
    'быстрый заработок', 'quick money', 'get rich', 'разбогатеть',
    'млм', 'mlm', 'сетевой маркетинг', 'network marketing', 'пирамида',

    # Реклама и спам
    'реклама', 'advertisement', 'промокод', 'promo code', 'скидка',
    'акция', 'sale', 'купон', 'coupon', 'розыгрыш', 'giveaway',
    'подпишись', 'подписывайся', 'наш канал', 'канал про вакансии',

    # Резюме (не вакансии)
    'ищу работу', 'looking for job', 'seeking position', 'мое резюме',
    'my resume', 'cv attached', 'hire me', 'возьмите меня',
    'ищу проект', 'ищу заказ', 'ищу подработку',

    # Неоплачиваемые позиции
    'стажировка без оплаты', 'unpaid internship', 'volunteer', 'волонтер',
    'бесплатно', 'free work', 'за опыт', 'for experience',
    'партнер', 'partner opportunity', 'equity only', 'только за процент',
    'commission only', 'только доля', 'только акции',

    # Сомнительные схемы
    'работа на дому без вложений', 'work from home no investment',
    'заработок в интернете', 'make money online', 'копипаст',
]

# Целевой профиль поиска:
# 1) Python-вакансии любого уровня
# 2) Junior/Trainee/Entry-level вакансии в любых IT-направлениях
# 3) AI/vibe-coding вакансии, даже если seniority не указан
PYTHON_CATEGORIES = {'Python', 'FastAPI'}
TECH_ROLE_CATEGORIES = {
    'Backend', 'Frontend', 'Fullstack', 'JavaScript', 'Go', 'Rust', 'Java',
    'PHP', 'DevOps', 'Cloud', 'QA', 'Mobile', 'Data Science', 'Blockchain',
    'Telegram', 'Automation'
}
SUPPORT_CATEGORIES = {'Remote'}
JUNIOR_CATEGORIES = {'Junior'}
SENIORITY_BLOCKERS = {'Middle', 'Senior'}
AI_CODER_CATEGORIES = {'AI Coder'}

# Региональные маркеры
REGION_MARKERS = {
    'cis': ['россия', 'russia', 'москва', 'moscow', 'спб', 'питер', 'petersburg',
            'киев', 'kiev', 'минск', 'minsk', 'казахстан', 'kazakhstan', 'снг', 'cis',
            'рф', 'rf', 'ru', 'украина', 'ukraine', 'беларусь', 'belarus'],
    'armenia': ['армения', 'armenia', 'ереван', 'yerevan', 'հայաստան', 'hayastan',
                'երևան', 'gyumri', 'гюмри', 'vanadzor', 'ванадзор', 'armenian', 'հայ'],
    'usa': ['usa', 'us ', 'united states', 'america', 'new york', 'san francisco',
            'silicon valley', 'california', 'texas', 'seattle', 'boston'],
    'europe': ['europe', 'uk', 'london', 'berlin', 'amsterdam', 'paris', 'germany',
               'netherlands', 'spain', 'italy', 'poland', 'eu ', 'european'],
    'global': ['remote', 'worldwide', 'global', 'international', 'anywhere', 'удаленно']
}


def calculate_score(text: str) -> Tuple[int, List[str], Optional[str]]:
    """
    Вычисляет score вакансии на основе весов ключевых слов.
    Возвращает: (score, matched_categories, region)
    """
    if not text:
        return 0, [], None

    text_lower = text.lower()

    # Проверка на исключения
    for exclude in EXCLUDE_KEYWORDS:
        if exclude in text_lower:
            return 0, [], None

    score = 0
    matched_categories = []

    # Подсчет score по категориям
    for category, data in KEYWORDS.items():
        weight = data['weight']
        keywords = data['keywords']

        for keyword in keywords:
            if keyword in text_lower:
                score += weight
                matched_categories.append(category)
                break  # Один матч на категорию

    # Бонус за сильные индикаторы вакансии
    has_strong_indicator = any(indicator in text_lower for indicator in STRONG_VACANCY_INDICATORS)
    if has_strong_indicator:
        score += 15  # Большой бонус

    # Бонус за слабые индикаторы
    weak_count = sum(1 for indicator in WEAK_VACANCY_INDICATORS if indicator in text_lower)
    if weak_count >= 2:
        score += 5

    # Определение региона
    region = None
    for reg, markers in REGION_MARKERS.items():
        if any(marker in text_lower for marker in markers):
            region = reg
            break

    return score, matched_categories, region


def is_target_vacancy(categories: List[str]) -> bool:
    """
    Фильтр под нужный профиль, чтобы не слать весь IT подряд.
    Python проходит на любом уровне; остальные IT-роли требуют junior.
    """
    category_set = set(categories)

    if category_set & PYTHON_CATEGORIES:
        return True

    if category_set & AI_CODER_CATEGORIES:
        return True

    if (
        category_set & JUNIOR_CATEGORIES
        and category_set & TECH_ROLE_CATEGORIES
        and not category_set & SENIORITY_BLOCKERS
    ):
        return True

    return False


def match_vacancy(text: str, min_score: int = 15) -> Optional[List[str]]:
    """
    Основная функция матчинга вакансий.
    min_score: минимальный score для считывания вакансией (по умолчанию 15)

    Возвращает список категорий если это вакансия, иначе None
    """
    score, categories, region = calculate_score(text)

    # Требуем минимальный score
    if score < min_score:
        return None

    # Требуем хотя бы одну категорию
    if not categories:
        return None

    if not is_target_vacancy(categories):
        return None

    return categories


def match_vacancy_detailed(text: str, min_score: int = 15) -> Optional[Dict]:
    """
    Расширенная версия с детальной информацией.
    Возвращает словарь с score, категориями и регионом.
    """
    score, categories, region = calculate_score(text)

    if score < min_score or not categories:
        return None

    if not is_target_vacancy(categories):
        return None

    return {
        'score': score,
        'categories': categories,
        'region': region,
        'confidence': 'high' if score >= 25 else 'medium' if score >= 20 else 'low'
    }


def extract_salary(text: str) -> Optional[str]:
    """
    Извлекает информацию о зарплате из текста.
    """
    # Паттерны для зарплаты (в порядке приоритета)
    patterns = [
        # Диапазоны с валютами
        r'(\d{1,3}(?:[\s,]\d{3})*)\s*[-–—]\s*(\d{1,3}(?:[\s,]\d{3})*)\s*(?:тыс|k|т\.р|тр|₽|руб)',  # 100-150 тыс, 100 000 - 150 000 руб
        r'(\$\d+(?:,?\d{3})*)\s*[-–—]\s*(\$?\d+(?:,?\d{3})*)',  # $1000-$2000, $1,000-2,000
        r'(€\d+(?:,?\d{3})*)\s*[-–—]\s*(€?\d+(?:,?\d{3})*)',    # €1000-€2000
        r'(\d{1,3}(?:[\s,]\d{3})*)\s*[-–—]\s*(\d{1,3}(?:[\s,]\d{3})*)\s*(?:usd|eur|rub|руб)',  # 1000-2000 USD

        # От/до паттерны
        r'от\s+(\d{1,3}(?:[\s,]\d{3})*)\s*(?:до\s+(\d{1,3}(?:[\s,]\d{3})*))?\s*(?:тыс|k|т\.р|тр|₽|руб)',  # от 100 до 150 тыс
        r'до\s+(\d{1,3}(?:[\s,]\d{3})*)\s*(?:тыс|k|т\.р|тр|₽|руб)',  # до 200 тыс

        # Плюс паттерны
        r'(\d{1,3}(?:[\s,]\d{3})*)\s*[+]\s*(?:тыс|k|т\.р|тр|₽|руб)',  # 150+ тыс

        # Общий паттерн с ключевыми словами
        r'(?:salary|зарплата|зп|оклад)[:\s]+([^\n.;]{5,50})',  # salary: ...
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            # Очищаем и форматируем результат
            salary_str = match.group(0).strip()
            # Убираем лишние пробелы
            salary_str = re.sub(r'\s+', ' ', salary_str)
            return salary_str

    return None
