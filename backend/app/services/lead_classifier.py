from __future__ import annotations

import re

SEO_KEYWORDS: dict[str, int] = {
    # Basic SEO terms.
    "seo": 5,
    "сео": 5,
    "сeо": 5,
    "sеo": 5,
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
    "нужен сео": 30,
    "ищу сео": 30,
    # Specialists and services.
    "seo специалист": 24,
    "сео специалист": 24,
    "seo агентство": 22,
    "сео агентство": 22,
    "seo компания": 20,
    "seo подрядчик": 24,
    "сео подрядчик": 24,
    "ищем seo": 30,
    "ищем сео": 30,
    "нужен подрядчик": 20,
    "ищем подрядчика": 20,
    # Audit and optimization.
    "seo аудит": 18,
    "сео аудит": 18,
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
}

INFORMATIONAL_PATTERNS: tuple[str, ...] = (
    "что такое",
    "кто знает что такое",
    "как работает",
    "объясните",
    "расскажите",
)

LEAD_SCORE_THRESHOLD = 10
MAX_SCORE = 100

_EXTRA_SPACE_RE = re.compile(r"\s+")
_NON_WORD_RE = re.compile(r"[^\w]+", re.UNICODE)
_MIXED_SEO_TRANSLATION = str.maketrans(
    {
        "с": "s",
        "е": "e",
        "о": "o",
    }
)


def _normalize_text(text: str) -> str:
    normalized = text.lower().strip()
    normalized = _NON_WORD_RE.sub(" ", normalized)
    normalized = _EXTRA_SPACE_RE.sub(" ", normalized)
    return normalized.translate(_MIXED_SEO_TRANSLATION)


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
