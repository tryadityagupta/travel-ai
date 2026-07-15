"""Deterministic parsing helpers for answers collected by the voice client."""

from __future__ import annotations

import re


_NUMBER_WORDS = {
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
}

_TENS_WORDS = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}

_DURATION_UNITS = {
    "hour": "hours",
    "hours": "hours",
    "day": "days",
    "days": "days",
    "night": "nights",
    "nights": "nights",
}


def parse_duration(answer: str) -> tuple[int, str] | None:
    """Return a positive duration and normalized unit from a spoken answer.

    Examples: ``"three nights"`` becomes ``(3, "nights")`` and
    ``"we have 48 hours"`` becomes ``(48, "hours")``.
    """

    normalized = answer.lower().strip()
    number_words_pattern = "|".join(_NUMBER_WORDS)

    for word, tens_value in _TENS_WORDS.items():
        def replace_tens(match: re.Match[str], base: int = tens_value) -> str:
            following_word = match.group(1)
            return str(base + _NUMBER_WORDS.get(following_word, 0))

        normalized = re.sub(
            rf"\b{word}(?:[-\s]+({number_words_pattern}))?\b",
            replace_tens,
            normalized,
        )

    for word, number in _NUMBER_WORDS.items():
        normalized = re.sub(rf"\b{word}\b", str(number), normalized)

    match = re.search(r"\b(\d+)\s*(hours?|days?|nights?)\b", normalized)
    if not match:
        return None

    value = int(match.group(1))
    if value <= 0:
        return None

    return value, _DURATION_UNITS[match.group(2)]


def normalise_user_id(name: str) -> str:
    """Make a stable, human-readable internal identifier from a spoken name."""

    identifier = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return identifier


def clean_speaker_name(answer: str) -> str:
    """Remove common conversational wrappers from a self-introduced name."""

    name = answer.strip().strip(".?! ")
    name = re.sub(r"^(?:my name is|this is|i am|i'm)\s+", "", name, flags=re.IGNORECASE)
    name = re.sub(r"\s+(?:is\s+)?speaking$", "", name, flags=re.IGNORECASE)
    return name.strip(".?! ")


def clean_destination(answer: str) -> str:
    """Keep the place name instead of storing a full spoken sentence."""

    destination = answer.strip().strip(".?! ")
    patterns = (
        r"^(?:i|we)(?:'d| would)?\s+(?:like|want)\s+to\s+(?:go|travel|visit)\s+to\s+",
        r"^(?:i|we)\s+(?:am|are)\s+(?:going|travelling|traveling)\s+to\s+",
        r"^(?:the\s+)?destination\s+(?:is|will be)\s+",
    )
    for pattern in patterns:
        destination = re.sub(pattern, "", destination, flags=re.IGNORECASE)
    return destination.strip(".?! ")


def clean_budget(answer: str) -> str:
    """Remove a spoken budget-label prefix while keeping the amount and currency."""

    budget = answer.strip().strip(".?! ")
    budget = re.sub(
        r"^(?:the\s+)?(?:total\s+)?(?:group\s+)?budget\s+(?:is|of)\s+",
        "",
        budget,
        flags=re.IGNORECASE,
    )
    return budget.strip(".?! ")
