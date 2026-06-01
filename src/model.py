from __future__ import annotations


def generate_text(prompt: str) -> dict:
    if not prompt.strip():
        return {
            "success": False,
            "text": "",
            "message": "Der Prompt ist leer.",
        }

    return {
        "success": False,
        "text": "",
        "message": (
            "Der lokale Modellaufruf ist vorbereitet, aber noch nicht aktiviert. "
            "Für diese Lektionen wird zuerst lokal gespeichert und analysiert."
        ),
    }


def personify_text_locally(original_text: str, profile: dict) -> str:
    text = original_text.strip()
    if not text:
        return ""

    formality = profile.get("formality", "neutral")
    tone = profile.get("tone", "ruhig und sachlich")
    average_length = profile.get("average_sentence_length", 0)

    result = text

    if formality == "eher formell":
        result = result.replace("Hi ", "Guten Tag ")
        result = result.replace("Hey ", "Guten Tag ")
        result = result.replace("LG", "Freundliche Grüsse")
    elif formality == "eher locker":
        result = result.replace("Sehr geehrte Damen und Herren", "Hallo")
        result = result.replace("Mit freundlichen Grüssen", "Liebe Grüsse")

    if tone == "kurz und knapp" and len(result) > 180:
        result = _shorten_text(result)
    elif tone == "ausführlich und erklärend" and len(result) < 220:
        result = f"{result}\n\nDas bedeutet für mich vor allem, dass der Inhalt klar und verständlich bleibt."

    if average_length and average_length <= 9:
        result = result.replace(", und ", ". Ausserdem ")

    return result


def _shorten_text(text: str) -> str:
    sentences = [part.strip() for part in text.replace("!", ".").replace("?", ".").split(".")]
    sentences = [sentence for sentence in sentences if sentence]
    if len(sentences) <= 2:
        return text
    return ". ".join(sentences[:2]) + "."
