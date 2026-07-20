from __future__ import annotations

import re
from functools import lru_cache

try:
    import pymorphy3
except ImportError as exc:  # pragma: no cover - environment guard
    raise ImportError(
        "Пакет pymorphy3 не установлен. Установите его командой:\n"
        "    pip install pymorphy3\n"
        "Он используется для лемматизации (приведения слов к словарной "
        "форме), чтобы классификатор распознавал разные словоформы: "
        "падежи, число, время глаголов и т.д."
    ) from exc

_morph = pymorphy3.MorphAnalyzer(lang="ru")

# ---------------------------------------------------------------------------
# Ключевые фразы можно писать в любой естественной форме — при загрузке
# модуля они автоматически приводятся к тем же нормальным формам слов
# (леммам), что и входящий текст. Поэтому больше не нужно перечислять
# "продвижение" / "продвижения" / "продвижением" по отдельности, и не
# нужно дублировать фразы в латинице и кириллице для "seo" — это тоже
# обрабатывается автоматически (см. _looks_like_seo).
# ---------------------------------------------------------------------------
SEO_KEYWORDS: dict[str, int] = {
    # Basic SEO terms.
    "seo": 5,
    # Promotion.
    "seo продвижение": 18,
    "продвижение сайта": 16,
    "раскрутка сайта": 16,
    "вывести сайт в топ": 18,
    "вывод в топ": 14,
    "топ google": 12,
    "топ гугл": 12,
    "топ яндекс": 12,
    "позиции в google": 12,
    "позиции в гугл": 12,
    "позиции в яндекс": 12,
    "поисковое продвижение": 16,
    "поисковая оптимизация": 16,
    "органический трафик": 12,
    # Commercial intent.
    "сколько стоит seo": 24,
    "цена seo": 20,
    "стоимость seo": 20,
    "бюджет на seo": 22,
    "заказать seo": 28,
    "купить seo": 28,
    "нужен seo": 30,
    "ищу seo": 30,
    # Specialists and services.
    "seo специалист": 24,
    "seo агентство": 22,
    "seo компания": 20,
    "seo подрядчик": 24,
    "ищем seo": 30,
    "нужен подрядчик": 20,
    "ищем подрядчика": 20,
    # Audit and optimization.
    "seo аудит": 18,
    "аудит сайта": 14,
    "оптимизация сайта": 14,
    "техническое seo": 16,
    "внутренняя оптимизация": 14,
    "внешняя оптимизация": 14,
    # Traffic and marketing.
    "увеличить трафик": 18,
    "рост трафика": 12,
    "поисковый трафик": 12,
    "привести трафик": 18,
    "лиды с поиска": 20,
    "маркетинг сайта": 12,
    "продвижение бизнеса онлайн": 16,
    # Keyword research and semantics.
    "подбор ключевых слов": 14,
    "семантическое ядро": 14,
    "кластеризация запросов": 12,
    "анализ поисковых запросов": 12,
    "частотность запросов": 10,
    "низкочастотные запросы": 10,
    "коммерческие запросы": 12,
    # Content.
    "seo копирайтинг": 14,
    "seo тексты": 12,
    "оптимизация контента": 12,
    "уникальный контент для сайта": 10,
    "контент маркетинг": 10,
    "seo статьи": 12,
    # Technical SEO.
    "техническая оптимизация сайта": 18,
    "индексация сайта": 14,
    "скорость загрузки сайта": 12,
    "core web vitals": 12,
    "микроразметка сайта": 10,
    "дубли страниц": 10,
    "битые ссылки": 10,
    "мобильная версия сайта": 8,
    "адаптивная верстка": 8,
    "robots.txt": 8,
    "sitemap": 8,
    "каннибализация запросов": 10,
    "чистка сайта от мусора": 10,
    # Link building.
    "наращивание ссылочной массы": 16,
    "ссылочный профиль": 12,
    "линкбилдинг": 16,
    "беклинки": 12,
    "обратные ссылки": 12,
    "покупка ссылок": 14,
    "донорские сайты": 10,
    "качественные ссылки на сайт": 14,
    # Local SEO.
    "локальное seo": 16,
    "продвижение в картах": 14,
    "google мой бизнес": 12,
    "яндекс бизнес": 12,
    "гео продвижение": 12,
    "продвижение по регионам": 12,
    # E-commerce SEO.
    "seo для интернет магазина": 20,
    "оптимизация карточек товара": 12,
    "продвижение интернет магазина": 18,
    "seo для маркетплейса": 16,
    # Analytics and reporting.
    "seo отчет": 14,
    "аналитика сайта": 10,
    "яндекс метрика": 8,
    "google analytics": 8,
    "google search console": 10,
    "отчет по позициям": 12,
    "мониторинг позиций сайта": 12,
    # Penalties and recovery.
    "попал под фильтр": 18,
    "санкции яндекса": 16,
    "пессимизация сайта": 16,
    "бан в поиске": 16,
    "восстановление после фильтра": 20,
    "выход из под фильтра": 20,
    "сайт вылетел из индекса": 18,
    # Competitor analysis.
    "анализ конкурентов": 12,
    "конкурентный анализ сайта": 12,
    # Commercial / consulting.
    "seo под ключ": 26,
    "комплексное продвижение сайта": 20,
    "seo стратегия": 16,
    "seo консультация": 18,
    "seo консалтинг": 18,
    "тарифы на seo": 18,
    "прайс на seo продвижение": 20,
    "seo пакет услуг": 18,
    "seo сопровождение": 18,
    "seo продвижение под ключ": 26,
    "договор на seo продвижение": 20,
    # Platforms and CMS.
    "продвижение сайта на wordpress": 14,
    "seo для bitrix": 14,
    "seo для tilda": 14,
    "seo для wordpress": 14,
    "seo для opencart": 14,
    # Roles.
    "seo менеджер": 16,
    "seo оптимизатор": 16,
    "seo эксперт": 16,
    "вебмастер": 8,
    "seo фрилансер": 18,
    # Borrowed English terms (often typed as-is).
    "keyword research": 10,
    "link building": 14,
    "backlinks": 10,
    "on page seo": 12,
    "off page seo": 12,
    "content marketing": 8,
    "serp": 6,
    "white hat seo": 10,
    "black hat seo": 10,
}

INFORMATIONAL_PATTERNS: tuple[str, ...] = (
    "что такое",
    "кто знает что такое",
    "как работает",
    "объясните",
    "расскажите",
    "как сделать",
    "как настроить",
    "инструкция по",
    "гайд по",
    "статья про",
    "разница между",
)

LEAD_SCORE_THRESHOLD = 10
MAX_SCORE = 100

_WORD_RE = re.compile(r"[a-zа-яё]+", re.IGNORECASE)

# Кириллические "с"/"е"/"о" визуально совпадают с латинскими "s"/"e"/"o".
# Если после такой замены 3-буквенный токен превращается ровно в "seo",
# значит перед нами одно из смешанных написаний: "сео", "сeо", "sеo" и
# т.п. Проверяем это на уровне отдельного слова, а не всего текста,
# чтобы не портить кириллицу в остальных словах перед лемматизацией.
_SEO_HOMOGLYPH_MAP = str.maketrans({"с": "s", "е": "e", "о": "o"})


def _looks_like_seo(token: str) -> bool:
    return len(token) == 3 and token.translate(_SEO_HOMOGLYPH_MAP) == "seo"


@lru_cache(maxsize=8192)
def _lemmatize_word(word: str) -> str:
    if _looks_like_seo(word):
        return "seo"
    if word.isascii():
        # Английские слова (google, etc.) pymorphy не разбирает —
        # оставляем как есть.
        return word
    return _morph.parse(word)[0].normal_form


@lru_cache(maxsize=4096)
def _normalize_text(text: str) -> str:
    tokens = _WORD_RE.findall(text.lower())
    return " ".join(_lemmatize_word(token) for token in tokens)


_NORMALIZED_SEO_KEYWORDS: tuple[tuple[str, str, int], ...] = tuple(
    (_normalize_text(keyword), keyword, weight)
    for keyword, weight in SEO_KEYWORDS.items()
)
_NORMALIZED_INFORMATIONAL_PATTERNS: tuple[str, ...] = tuple(
    _normalize_text(pattern) for pattern in INFORMATIONAL_PATTERNS
)


class LeadClassifier:
    @staticmethod
    def classify(text: str) -> dict:
        normalized_text = _normalize_text(text)
        if not normalized_text:
            return {
                "is_lead": False,
                "score": 0,
                "category": None,
                "matched_keywords": [],
            }

        matched_keywords: list[str] = []
        matched_normalized_keywords: set[str] = set()
        score = 0

        for normalized_keyword, keyword, weight in _NORMALIZED_SEO_KEYWORDS:
            if not normalized_keyword:
                continue
            if normalized_keyword in normalized_text:
                if normalized_keyword in matched_normalized_keywords:
                    continue

                matched_normalized_keywords.add(normalized_keyword)
                matched_keywords.append(keyword)
                score += weight

        has_informational_intent = any(
            pattern in normalized_text
            for pattern in _NORMALIZED_INFORMATIONAL_PATTERNS
        )
        if has_informational_intent:
            score = max(0, score - 8)

        score = min(score, MAX_SCORE)
        is_lead = bool(matched_keywords) and score >= LEAD_SCORE_THRESHOLD

        return {
            "is_lead": is_lead,
            "score": score,
            "category": "seo" if is_lead else None,
            "matched_keywords": matched_keywords,
        }