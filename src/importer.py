"""Import-Pipeline – Text/PDF/DOCX-Extraktion, Segmentierung, WhatsApp-Parser."""

import re
from io import BytesIO

from src.quality import deduplicate

MIN_CHARS = 40
MAX_CHARS = 600

# WhatsApp-Zeile (iOS & Android): [01.06.2026, 14:23:45] oder 1.6.26, 14:23 -
_WA_LINE = re.compile(
    r"^\s*\[?"
    r"\d{1,2}[./]\d{1,2}[./]\d{2,4}"
    r",?\s+"
    r"\d{1,2}:\d{2}(?::\d{2})?"
    r"\s?(?:[APMapm]{2})?"
    r"\]?\s*[-\u2013]?\s*"
    r"(?P<rest>.*)$"
)
_WA_SENDER = re.compile(r"^([^:]{1,40}):\s?(.*)$")

_JUNK_PATTERNS = [
    r"<\s*Medien ausgeschlossen\s*>",
    r"<\s*Media omitted\s*>",
    r"<\s*Bild weggelassen\s*>",
    r"<\s*Audio weggelassen\s*>",
    r"Diese Nachricht wurde gelöscht",
    r"This message was deleted",
    r"^\s*\.\.\.\s*$",
]

_INVISIBLES = dict.fromkeys(map(ord, "\u200e\u200f\u2060\ufeff"), None)


def clean_invisibles(text: str) -> str:
    """Entfernt unsichtbare Unicode-Zeichen (LRM/RLM/word-joiner/BOM) und normalisiert Newlines/nbsp."""
    text = text.translate(_INVISIBLES)
    text = text.replace("\u00a0", " ")
    return text.replace("\r\n", "\n").replace("\r", "\n")


# ---------------------------------------------------------------- Datei-Extraktion

def extract_text(filename: str, raw: bytes) -> str:
    """Extrahiert Rohtext aus Upload (txt/md/pdf/docx)."""
    name = filename.lower()

    if name.endswith(".pdf"):
        import fitz  # PyMuPDF
        doc = fitz.open(stream=raw, filetype="pdf")
        text = "".join(page.get_text() for page in doc)
        doc.close()
    elif name.endswith(".docx"):
        from docx import Document
        doc = Document(BytesIO(raw))
        text = "\n".join(para.text for para in doc.paragraphs)
    else:  # txt / md
        text = raw.decode("utf-8", errors="replace")

    return clean_invisibles(text)


# ---------------------------------------------------------------- Segmentierung

def _bounded_chunks(text: str, limit: int):
    while len(text) > limit:
        boundary = max((index for index, char in enumerate(text[:limit + 1]) if char.isspace()), default=0)
        if boundary <= 0:
            boundary = limit
        yield text[:boundary].strip()
        text = text[boundary:].strip()
    if text:
        yield text


def split_into_examples(text: str, mode: str = "paragraph",
                        min_chars: int = MIN_CHARS, max_chars: int = MAX_CHARS) -> list[str]:
    """Segmentiert Rohtext in Beispiele.

    mode="paragraph": Split an Absätzen, lange Absätze an Satzgrenzen.
    mode="line": Jede Zeile ein Beispiel.
    """
    if not 0 < min_chars <= max_chars:
        raise ValueError("Expected 0 < min_chars <= max_chars")
    text = clean_invisibles(text)

    if mode == "line":
        return [chunk for line in text.split("\n")
                for chunk in _bounded_chunks(line.strip(), max_chars)
                if len(chunk) >= min_chars]

    examples = []
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if len(para) <= max_chars:
            if len(para) >= min_chars:
                examples.append(para)
            continue

        # Zu lang → an Satzgrenzen splitten
        current = ""
        for sentence in (chunk for part in re.split(r"(?<=[.!?])\s+", para)
                         for chunk in _bounded_chunks(part, max_chars)):
            if len((current + sentence).strip()) <= max_chars:
                current += sentence + " "
            else:
                if len(current.strip()) >= min_chars:
                    examples.append(current.strip())
                current = sentence + " "
        if len(current.strip()) >= min_chars:
            examples.append(current.strip())

    return examples


# ---------------------------------------------------------------- WhatsApp

def is_whatsapp_export(text: str) -> bool:
    """Heuristik: >=5 der ersten 300 Zeilen matchen das WhatsApp-Timestamp-Pattern."""
    lines = clean_invisibles(text).split("\n")[:300]
    matches = sum(1 for ln in lines if ln.strip() and _WA_LINE.match(ln))
    return matches >= 5


def parse_whatsapp(text: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Parst WhatsApp-Export (iOS & Android).

    Returns:
        ([(sender, message), ...], [eindeutige Sender, sortiert])
    """
    messages = []
    current_sender = None
    current_text = []

    for line in clean_invisibles(text).split("\n"):
        match = _WA_LINE.match(line)
        if match:
            if current_sender and current_text:
                messages.append((current_sender, "\n".join(current_text)))
            rest = match.group("rest")
            sender_match = _WA_SENDER.match(rest)
            if sender_match:
                current_sender = sender_match.group(1).strip()
                current_text = [sender_match.group(2)]
            else:
                # Systemzeile ohne Sender (z.B. "Nachrichten sind verschlüsselt")
                current_sender = None
                current_text = []
        elif current_sender is not None:
            current_text.append(line)

    if current_sender and current_text:
        messages.append((current_sender, "\n".join(current_text)))

    senders = sorted({sender for sender, _ in messages})
    return messages, senders


def _is_junk(text: str) -> bool:
    """Filtert Medien-/Gelöscht-Platzhalter."""
    return any(re.search(p, text, re.IGNORECASE) for p in _JUNK_PATTERNS)


def whatsapp_examples(text: str, sender: str,
                      min_chars: int = MIN_CHARS, max_chars: int = MAX_CHARS) -> list[str]:
    """Extrahiert Beispiele nur von einem bestimmten Sender (Junk & URLs gefiltert)."""
    messages, _ = parse_whatsapp(text)
    examples = []

    for msg_sender, msg_text in messages:
        if msg_sender != sender or _is_junk(msg_text):
            continue

        msg_text = re.sub(r"https?://\S+", "", msg_text).strip()
        if not msg_text:
            continue

        if len(msg_text) > max_chars:
            for sentence in re.split(r"(?<=[.!?])\s+", msg_text):
                if len(sentence.strip()) >= min_chars:
                    examples.append(sentence.strip())
        elif len(msg_text) >= min_chars:
            examples.append(msg_text)

    return deduplicate(examples)
