"""Qualitäts-Filterung – 3-Schritt-Pipeline: is_usable, professional_score, deduplicate."""

import re

# Schweizerdeutsch-Dialekt-Marker
DIALECT_WORDS = ["isch", "gsi", "nöd", "chli", "ächt", "öpis", "hesch", "bisch", "gäll", "uf", "zäme"]

# Höflichkeits-Marker
POLITE_PHRASES = [
    "vielen dank", "danke", "bitte", "lieber", "liebe", "freundliche grüsse",
    "beste grüsse", "mit freundlichen", "gerne", "entschuldigung", "verständnis",
]

# Slang-Marker (Abzug)
SLANG_WORDS = ["lol", "digga", "safe", "moin", "bruder", "bro", "sigma", "cringe", "sus", "wallah"]

# Poesie-Marker (für professionellen Stil unpassend)
POETRY_WORDS = ["seele", "erlösung", "dunkelheit", "ewigkeit", "sehnsucht"]

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001F5FF\U0001F600-\U0001F64F\U0001F680-\U0001F6FF\U0001F900-\U0001F9FF\u2600-\u27BF]"
)

MIN_SCORE = 1.5


def is_usable(text: str) -> bool:
    """Basis-Filter: Min. 40 Zeichen, keine Commands/Chatlogs, kein starker Dialekt."""
    text = text.strip()
    if len(text) < 40:
        return False

    # Keine Bot-Commands
    if text[0] in ("/", "!", ".", "?"):
        return False

    # Keine Chatlog-Timestamps
    if "Today at" in text or re.search(r"\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)", text):
        return False

    # Min. 50% alphabetische Zeichen
    if sum(1 for c in text if c.isalpha()) / len(text) < 0.5:
        return False

    # Dialekt-Filter (Schweizerdeutsch)
    words = set(re.findall(r"[a-zäöü]+", text.lower()))
    dialect_hits = sum(1 for w in DIALECT_WORDS if w in words)
    if dialect_hits > 3:
        return False

    return True


def professional_score(text: str) -> float:
    """Bewertet Tonfall & Formalität. Texte unter MIN_SCORE (1.5) werden verworfen."""
    score = 0.0
    lower = text.lower()

    # Höflichkeits-Marker
    for phrase in POLITE_PHRASES:
        score += lower.count(phrase) * 2.5

    # Konjunktiv
    tokens = lower.split()
    score += sum(1 for w in ("würde", "könnte", "hätte", "sollte") if w in tokens) * 0.8

    # Satzanzahl
    if len(re.findall(r"[.!?]+", text)) >= 2:
        score += 1.5

    # Satzende vorhanden
    stripped = text.rstrip()
    if stripped and stripped[-1] in ".!?":
        score += 1.0

    # Längen-Sweet-Spot
    if 80 <= len(text) <= 450:
        score += 1.5

    # Slang-Abzug
    score -= sum(1 for s in SLANG_WORDS if s in tokens) * 2.0

    # Poesie-Abzug
    score -= sum(1 for w in POETRY_WORDS if w in lower) * 3.0

    # CAPS-Abzug
    letters = [c for c in text if c.isalpha()]
    if letters:
        upper_ratio = sum(1 for c in letters if c.isupper()) / len(letters)
        if upper_ratio > 0.8:
            score -= 3.0
        elif upper_ratio > 0.4:
            score -= 1.0

    # Emoji-Abzug
    score -= len(_EMOJI_RE.findall(text)) * 0.5

    return max(0.0, score)


def deduplicate(texts: list[str]) -> list[str]:
    """Entfernt Duplikate (normalisierte erste 40 Zeichen)."""
    seen = set()
    result = []
    for text in texts:
        normalized = re.sub(r"\s+", " ", text[:40].lower()).strip()
        if normalized and normalized not in seen:
            seen.add(normalized)
            result.append(text)
    return result


def filter_examples(candidates: list[str], min_score: float = MIN_SCORE) -> list[str]:
    """Komplette 3-Schritt-Pipeline: is_usable → professional_score → deduplicate."""
    passed = [t for t in candidates if is_usable(t) and professional_score(t) >= min_score]
    return deduplicate(passed)
