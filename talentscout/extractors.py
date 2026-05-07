"""Deterministic extraction and validation for candidate answers."""

from __future__ import annotations

import re

from .constants import INFO_FIELDS

EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)
PHONE_RE = re.compile(r"(?:\+?\d[\d\s().-]{6,}\d)")
EXPERIENCE_RE = re.compile(
    r"(?P<years>\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?|yoe)\b",
    re.IGNORECASE,
)
NUMBER_WORDS = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
    "twenty": 20,
}


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def is_exit_intent(text: str, exit_keywords: set[str]) -> bool:
    words = set(re.sub(r"[^\w\s]", " ", (text or "").lower()).split())
    return bool(words & exit_keywords)


def looks_unclear(text: str) -> bool:
    clean = normalize_whitespace(text)
    if len(clean) < 2:
        return True
    if not re.search(r"[A-Za-z0-9]", clean):
        return True
    compact = re.sub(r"\s+", "", clean.lower())
    if len(compact) >= 6 and len(set(compact)) <= 2:
        return True
    return False


def extract_email(text: str) -> str | None:
    match = EMAIL_RE.search(text or "")
    return match.group(0) if match else None


def extract_phone(text: str) -> str | None:
    match = PHONE_RE.search(text or "")
    if not match:
        return None
    phone = normalize_whitespace(match.group(0))
    digits = re.sub(r"\D", "", phone)
    if 7 <= len(digits) <= 15:
        return phone
    return None


def extract_years(text: str) -> str | None:
    clean = normalize_whitespace(text)
    match = EXPERIENCE_RE.search(clean)
    if match:
        years = match.group("years").rstrip("0").rstrip(".")
        return f"{years} years"
    if re.fullmatch(r"\d+(?:\.\d+)?\+?", clean):
        return f"{clean.rstrip('+')} years"
    word_match = re.search(
        r"\b(?P<word>" + "|".join(NUMBER_WORDS) + r")\b\s*(?:years?|yrs?|yoe)\b",
        clean,
        re.IGNORECASE,
    )
    if word_match:
        years = NUMBER_WORDS[word_match.group("word").lower()]
        return f"{years} years"
    return None


def clean_name(text: str) -> str | None:
    clean = normalize_whitespace(text)
    clean = re.sub(
        r"^(?:my\s+name\s+is|i\s+am|i'm|name\s*[:=-]|full\s+name\s*[:=-])\s*",
        "",
        clean,
        flags=re.IGNORECASE,
    ).strip(" ,.;")
    if extract_email(clean) or extract_phone(clean):
        return None
    if not re.search(r"[A-Za-z]", clean):
        return None
    if len(clean) > 80:
        return None
    return clean


def normalize_tech_stack(text: str) -> str | None:
    clean = normalize_whitespace(text)
    if looks_unclear(clean):
        return None
    pieces = re.split(r",|/|\||;|\band\b|\n", clean, flags=re.IGNORECASE)
    techs: list[str] = []
    seen: set[str] = set()
    for piece in pieces:
        item = re.sub(
            r"^(and|with|using|plus)\s+", "", piece.strip(), flags=re.IGNORECASE
        )
        item = re.sub(r"\s+", " ", item)
        if not item:
            continue
        key = item.lower()
        if key not in seen:
            techs.append(item)
            seen.add(key)
    if not techs:
        return None
    return ", ".join(techs)


def extract_field_value(field: str, text: str) -> tuple[str | None, str | None]:
    """Extract a candidate field from free text.

    Returns ``(value, error_message)``. The error is candidate-facing and can be
    used directly in a clarification prompt.
    """

    clean = normalize_whitespace(text)
    if field not in INFO_FIELDS:
        return clean, None
    if looks_unclear(clean):
        return None, "I did not quite catch that."

    if field == "name":
        value = clean_name(clean)
        if not value:
            return None, "Please enter a name using letters."
        return value, None

    if field == "email":
        value = extract_email(clean)
        if not value:
            return None, "Please enter a valid email address."
        return value, None

    if field == "phone":
        value = extract_phone(clean)
        if not value:
            return (
                None,
                "Please enter a valid phone number, including country code if applicable.",
            )
        return value, None

    if field == "experience":
        value = extract_years(clean)
        if not value:
            return None, "Please share your experience in years, for example 3 years."
        return value, None

    if field in {"position", "location"}:
        if len(clean) > 120:
            return None, "Please keep this answer brief."
        return clean, None

    if field == "tech_stack":
        value = normalize_tech_stack(clean)
        if not value:
            return (
                None,
                "Please list at least one language, framework, database, cloud platform, or tool.",
            )
        return value, None

    return clean, None


def _extract_labeled_value(text: str, labels: list[str]) -> str | None:
    label_pattern = "|".join(re.escape(label) for label in labels)
    match = re.search(
        rf"\b(?:{label_pattern})\b\s*(?:is|are|:|=|-)?\s*(?P<value>[^;\n]+)",
        text,
        re.IGNORECASE,
    )
    if not match:
        return None
    value = match.group("value").strip(" ,.")
    value = re.split(
        r"\s+(?:and\s+)?(?:email|phone|mobile|experience|years|role|position|location|based|tech\s+stack|stack|skills)\b",
        value,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]
    return normalize_whitespace(value.strip(" ,.;")) or None


def extract_candidate_details(text: str, expected_field: str | None = None) -> dict:
    """Extract multiple fields when the candidate provides a compact profile dump."""

    clean = normalize_whitespace(text)
    updates: dict[str, str] = {}
    if not clean:
        return updates

    email = extract_email(clean)
    if email:
        updates["email"] = email

    phone = extract_phone(clean)
    if phone:
        updates["phone"] = phone

    years = extract_years(clean)
    if years:
        updates["experience"] = years

    labeled_name = _extract_labeled_value(clean, ["name", "full name"])
    if labeled_name:
        name = clean_name(labeled_name)
        if name:
            updates["name"] = name
    elif expected_field == "name":
        first_chunk = re.split(EMAIL_RE, clean, maxsplit=1)[0]
        first_chunk = re.split(PHONE_RE, first_chunk, maxsplit=1)[0]
        first_chunk = re.split(r",|;|\|", first_chunk, maxsplit=1)[0]
        name = clean_name(first_chunk)
        if name and len(name.split()) <= 5:
            updates["name"] = name

    position = _extract_labeled_value(
        clean,
        ["position", "role", "desired role", "desired position", "job"],
    )
    if position:
        updates["position"] = position

    location = _extract_labeled_value(clean, ["location", "based in", "city"])
    if location:
        updates["location"] = location

    tech_stack = _extract_labeled_value(
        clean,
        ["tech stack", "stack", "technologies", "skills", "tools"],
    )
    if tech_stack:
        normalized_stack = normalize_tech_stack(tech_stack)
        if normalized_stack:
            updates["tech_stack"] = normalized_stack

    return updates


def merge_candidate_info(current: dict, updates: dict) -> dict:
    merged = {**current}
    for field in INFO_FIELDS:
        value = updates.get(field)
        if value:
            merged[field] = value
    return merged


def first_name(candidate_info: dict) -> str:
    name = normalize_whitespace(candidate_info.get("name", ""))
    return name.split()[0] if name else ""
