from __future__ import annotations

import re
from collections import Counter


WORD_PATTERN = re.compile(r"[A-Za-zÄÖÜäöüß]+")
SENTENCE_PATTERN = re.compile(r"[.!?]+")

STOPWORDS = {
    "aber",
    "als",
    "am",
    "an",
    "auch",
    "auf",
    "aus",
    "bei",
    "bin",
    "bis",
    "da",
    "das",
    "dass",
    "dem",
    "den",
    "der",
    "des",
    "die",
    "du",
    "ein",
    "eine",
    "einem",
    "einen",
    "einer",
    "es",
    "für",
    "habe",
    "hat",
    "ich",
    "im",
    "in",
    "ist",
    "mit",
    "nicht",
    "noch",
    "oder",
    "sich",
    "sie",
    "und",
    "von",
    "war",
    "weil",
    "wenn",
    "wie",
    "wir",
    "zu",
    "zum",
}


def analyze_profile(training_texts: list[dict]) -> dict:
    texts = [entry.get("text", "") for entry in training_texts if entry.get("text")]
    combined_text = "\n".join(texts)

    words = _extract_words(combined_text)
    sentences = _extract_sentences(combined_text)

    return {
        "text_count": len(texts),
        "top_words": _top_words(words),
        "average_sentence_length": _average_sentence_length(sentences),
        "sentence_starts": _sentence_starts(sentences),
        "tone": _estimate_tone(combined_text, sentences),
        "formality": _estimate_formality(combined_text),
        "typical_phrases": _typical_phrases(words),
    }


def _extract_words(text: str) -> list[str]:
    return [word.lower() for word in WORD_PATTERN.findall(text)]


def _extract_sentences(text: str) -> list[str]:
    raw_sentences = SENTENCE_PATTERN.split(text)
    return [sentence.strip() for sentence in raw_sentences if sentence.strip()]


def _top_words(words: list[str]) -> list[dict]:
    useful_words = [word for word in words if word not in STOPWORDS and len(word) > 2]
    counter = Counter(useful_words)
    return [{"word": word, "count": count} for word, count in counter.most_common(10)]


def _average_sentence_length(sentences: list[str]) -> float:
    if not sentences:
        return 0.0

    lengths = [len(_extract_words(sentence)) for sentence in sentences]
    return round(sum(lengths) / len(lengths), 1)


def _sentence_starts(sentences: list[str]) -> list[str]:
    starts = []
    for sentence in sentences:
        words = WORD_PATTERN.findall(sentence)
        if words:
            starts.append(" ".join(words[:3]))

    counter = Counter(starts)
    return [start for start, _count in counter.most_common(5)]


def _estimate_tone(text: str, sentences: list[str]) -> str:
    if not text.strip():
        return "noch nicht erkennbar"

    exclamation_count = text.count("!")
    average_length = _average_sentence_length(sentences)

    if exclamation_count >= 3:
        return "lebendig und direkt"
    if average_length >= 18:
        return "ausführlich und erklärend"
    if average_length and average_length <= 9:
        return "kurz und knapp"
    return "ruhig und sachlich"


def _estimate_formality(text: str) -> str:
    lower_text = text.lower()
    formal_hits = sum(
        phrase in lower_text
        for phrase in ["sehr geehrte", "freundliche grüße", "mit freundlichen grüßen", "sie"]
    )
    informal_hits = sum(
        phrase in lower_text
        for phrase in ["hey", "hi", "lg", "du", "cool", "ok"]
    )

    if formal_hits > informal_hits:
        return "eher formell"
    if informal_hits > formal_hits:
        return "eher locker"
    return "neutral"


def _typical_phrases(words: list[str]) -> list[str]:
    phrases = []

    for size in (2, 3):
        for index in range(len(words) - size + 1):
            phrase_words = words[index : index + size]
            if any(word in STOPWORDS for word in phrase_words):
                continue
            phrases.append(" ".join(phrase_words))

    counter = Counter(phrases)
    return [phrase for phrase, count in counter.most_common(5) if count > 1]

