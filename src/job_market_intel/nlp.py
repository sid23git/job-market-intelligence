from __future__ import annotations

import re
from collections import Counter

from job_market_intel.taxonomy import ROLE_FAMILIES, SKILL_ALIASES, SKILL_TAXONOMY


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value.strip().lower())


def _contains_alias(text: str, alias: str) -> bool:
    alias = alias.lower()
    if any(symbol in alias for symbol in {"+", "#", "/", ".", "-"}):
        return alias in text
    return re.search(rf"\b{re.escape(alias)}\b", text) is not None


def iter_canonical_skills() -> list[str]:
    skills: list[str] = []
    for category_skills in SKILL_TAXONOMY.values():
        skills.extend(category_skills)
    return skills


def extract_skills(*text_parts: str, max_skills: int | None = None) -> tuple[str, ...]:
    text = normalize_text(" ".join(part for part in text_parts if part))
    matches: list[str] = []
    for skill in iter_canonical_skills():
        aliases = [skill, *SKILL_ALIASES.get(skill, [])]
        if any(_contains_alias(text, alias) for alias in aliases):
            matches.append(skill)
    if max_skills is not None:
        matches = matches[:max_skills]
    return tuple(matches)


def infer_role_family(title: str, description: str) -> str:
    text = normalize_text(f"{title} {description}")
    scores: Counter[str] = Counter()
    for role, keywords in ROLE_FAMILIES.items():
        for keyword in keywords:
            if _contains_alias(text, keyword):
                scores[role] += 2 if keyword in normalize_text(title) else 1
    if not scores:
        return "Software/Data Platform"
    return scores.most_common(1)[0][0]


def infer_experience_level(title: str, description: str) -> str:
    text = normalize_text(f"{title} {description}")
    if any(token in text for token in ["intern", "0-1", "fresher", "entry level", "graduate"]):
        return "Entry"
    if any(token in text for token in ["senior", "lead", "staff", "principal", "6+", "7+"]):
        return "Senior"
    if any(token in text for token in ["manager", "head of", "director"]):
        return "Leadership"
    return "Mid"


def parse_salary_lpa(text: str) -> tuple[float, float]:
    normalized = normalize_text(text)
    range_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:-|to)\s*(\d+(?:\.\d+)?)\s*lpa", normalized)
    if range_match:
        return float(range_match.group(1)), float(range_match.group(2))

    single_match = re.search(r"(\d+(?:\.\d+)?)\s*lpa", normalized)
    if single_match:
        value = float(single_match.group(1))
        return max(0.0, value - 2.0), value + 2.0

    return 8.0, 18.0

