"""Statistik – Schreibprofil-Merkmale (F-09), Top-10-Wörter (F-14), Output-Vergleich (F-15)."""

import re
from collections import Counter

from src.quality import professional_score

# Deutsche Funktionswörter, die in Top-10 nicht interessieren
STOPWORDS = {
    "aber", "alle", "allem", "allen", "aller", "alles", "also", "auch", "beim",
    "bist", "dann", "dass", "dein", "deine", "dem", "den", "denn", "der", "des",
    "dessen", "dich", "die", "dies", "diese", "diesem", "diesen", "dieser",
    "dieses", "dir", "doch", "dort", "durch", "eine", "einem", "einen", "einer",
    "eines", "euch", "euer", "für", "habe", "haben", "hast", "hat", "hatte",
    "hier", "ihm", "ihn", "ihnen", "ihr", "ihre", "ihrem", "ihren", "ihrer",
    "ist", "jede", "jedem", "jeden", "jeder", "jedes", "kann", "kein", "keine",
    "können", "machen", "mein", "meine", "meinem", "meinen", "meiner", "mich",
    "mir", "mit", "muss", "nach", "nicht", "noch", "nur", "oder", "ohne",
    "schon", "sein", "seine", "seinem", "seinen", "seiner", "sich", "sie",
    "sind", "sollen", "und", "uns", "unser", "unsere", "viel", "vom", "von",
    "vor", "war", "waren", "warum", "was", "weil", "wenn", "werde", "werden",
    "wie", "wieder", "will", "wird", "wirst", "wurde", "während", "über",
}


def _words(text: str) -> list[str]:
    return re.findall(r"[A-Za-zÄÖÜäöüß]+", text.lower())


def profile_stats(examples: list[str]) -> dict:
    """Berechnet 6 Merkmale: Beispiele, Wörter, Ø-Satzlänge, Ø-Wortlänge, Formalität, Top-10."""
    all_text = " ".join(examples)
    words = _words(all_text)
    sentences = [s for s in re.split(r"[.!?]+", all_text) if s.strip()]

    avg_sentence_len = len(words) / len(sentences) if sentences else 0.0
    avg_word_len = sum(len(w) for w in words) / len(words) if words else 0.0
    formality = (
        sum(professional_score(ex) for ex in examples) / len(examples) if examples else 0.0
    )

    return {
        "num_examples": len(examples),
        "total_words": len(words),
        "avg_sentence_len": round(avg_sentence_len, 1),
        "avg_word_len": round(avg_word_len, 1),
        "formality": round(formality, 1),
        "top_words": top_words(examples),
    }


def top_words(examples: list[str], n: int = 10) -> list[tuple[str, int]]:
    """Top-N charakteristische Wörter (>3 Zeichen, ohne Stopwords)."""
    counter = Counter(
        w for w in _words(" ".join(examples))
        if len(w) > 3 and w not in STOPWORDS
    )
    return counter.most_common(n)


def overlap_percent(text: str, examples: list[str], n: int = 10) -> float:
    """Output-Vergleich: % der Top-N Profilwörter, die im Text vorkommen."""
    top = [w for w, _ in top_words(examples, n)]
    if not top:
        return 0.0
    text_words = set(_words(text))
    matched = sum(1 for w in top if w in text_words)
    return round(matched / len(top) * 100, 1)
