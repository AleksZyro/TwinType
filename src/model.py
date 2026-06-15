"""Model-Layer – Ollama-HTTP-Integration, Few-Shot-Prompting, personify & create_text."""

import json
import re
import urllib.error
import urllib.request

from src.stats import STOPWORDS

OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5:7b-instruct-q4_K_M"
_TIMEOUT = 600  # Sekunden – Ollama kann auf CPU-only langsam sein
_NUM_CTX = 8192
_MAX_PREDICT = 2048
_EXAMPLE_MAX_CHARS = 600
_MAX_EXAMPLES = 4
_OVERLAP_THRESHOLD = 0.5


class OllamaError(Exception):
    """Ollama-spezifische Fehler (Verbindung, HTTP, JSON)."""


# ---------------------------------------------------------------- Status

def get_model_status() -> dict:
    """Prüft, ob Ollama läuft und das Modell verfügbar ist."""
    try:
        req = urllib.request.Request(
            f"{OLLAMA_URL}/api/tags", headers={"User-Agent": "TwinType/1.0"}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        models = data.get("models", [])
        if any(m.get("name", "").startswith(OLLAMA_MODEL) for m in models):
            return {"available": True, "message": "OK", "loaded_model": OLLAMA_MODEL}
        return {
            "available": True,
            "message": f"Modell {OLLAMA_MODEL} nicht geladen. Führe aus: ollama pull {OLLAMA_MODEL}",
            "loaded_model": None,
        }
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as e:
        return {
            "available": False,
            "message": f"Ollama läuft nicht ({e}). Starte mit: ollama serve",
            "loaded_model": None,
        }


# ---------------------------------------------------------------- Few-Shot-Filterung

def _word_set(text: str) -> set[str]:
    """Wörter >3 Zeichen, ohne deutsche Funktionswörter."""
    words = re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", text.lower())
    return {w for w in words if w not in STOPWORDS}


def _pick_examples(examples: list[str], task_text: str = "",
                   threshold: float = _OVERLAP_THRESHOLD) -> list[str]:
    """Wählt bis zu 4 Beispiele, die nicht zu ähnlich zur Aufgabe sind.

    Beispiele mit >=50% Wort-Überlappung zur Task werden übersprungen,
    damit das Modell den Stil übernimmt statt die Vorlage zu kopieren.
    """
    task_words = _word_set(task_text) if task_text.strip() else set()
    picked = []

    for example in examples:
        if len(example) > _EXAMPLE_MAX_CHARS:
            example = example[:_EXAMPLE_MAX_CHARS].rsplit(" ", 1)[0] + " …"

        if task_words:
            ex_words = _word_set(example)
            if ex_words:
                overlap = len(task_words & ex_words) / len(ex_words)
                if overlap >= threshold:
                    continue  # zu ähnlich → würde kopiert

        picked.append(example)
        if len(picked) >= _MAX_EXAMPLES:
            break

    return picked


# ---------------------------------------------------------------- Prompt-Konstruktion

def _build_system_prompt(guidance: str, examples: list[str], mode: str = "personify") -> str:
    examples_str = "\n".join(
        f"--- Beispiel {i + 1} ---\n{ex}" for i, ex in enumerate(examples)
    )

    if mode == "personify":
        return f"""Du bist ein Schreibassistent, der Texte im persönlichen Schreibstil einer bestimmten Person verfasst.

STIL dieser Person:
{guidance}

STILBEISPIELE (zeigen NUR den Schreibstil – Ton, Wortwahl, Satzbau – NICHT zum Kopieren!):
{examples_str}

AUFGABE:
Schreibe den Text des Nutzers in GENAU diesem persönlichen Stil um.

REGELN (STRIKTE EINHALTUNG):
1. Behalte ALLE Fakten, Namen, Zahlen, Orte, Zeitangaben exakt bei
2. Ändere nur: Wortwahl, Satzbau, Ton – NICHT den Inhalt oder die Bedeutung
3. Kopiere NIEMALS Sätze aus den Beispielen
4. Erfinde KEINE neuen Informationen
5. Behalte die logische Struktur und Bedeutung des Originals
6. Wenn das Original keine Anrede hat, füge keine hinzu
7. Schreibe auf Hochdeutsch mit Schweizer Schreibweise (ss statt ß)

BEGINNE SOFORT MIT DEM UMGESCHRIEBENEN TEXT (KEINE INTRO WIE "HIER IST..."):"""

    if mode == "create":
        return f"""Du bist ein Schreibassistent, der neue Texte im persönlichen Schreibstil einer bestimmten Person verfasst.

STIL dieser Person:
{guidance}

STILBEISPIELE (zeigen NUR den Schreibstil – Ton, Wortwahl, Satzbau – NICHT zum Kopieren!):
{examples_str}

AUFGABE:
Verfasse einen VÖLLIG NEUEN Text in genau diesem persönlichen Stil basierend auf dem Schreibauftrag des Nutzers.

REGELN (STRIKTE EINHALTUNG):
1. Schreibe einen neuen, eigenständigen Text (NICHT aus Beispielen kopieren)
2. Nutze den Stil (Wortwahl, Satzbau, Ton) – NICHT Beispiel-Inhalte
3. Erfinde KEINE Gründe, Fakten, Zahlen oder Daten – halte dich an die Aufgabe
4. Bleibe realistisch und glaubwürdig; nutze Platzhalter wie [Name] wenn nötig
5. Wenn der Auftrag vage ist, mache sinnvolle, realistische Annahmen
6. Schreibe auf Hochdeutsch mit Schweizer Schreibweise (ss statt ß)

BEGINNE SOFORT MIT DEM TEXT (KEINE INTRO):"""

    raise ValueError(f"Unbekannter Modus: {mode}")


# ---------------------------------------------------------------- Ollama-HTTP

def _generate(system_prompt: str, user_prompt: str,
              temperature: float = 0.3, num_predict: int = 768) -> str:
    """Generiert Text via Ollama Chat-API (POST /api/chat, stream=false)."""
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "options": {
            "temperature": temperature,
            "num_predict": num_predict,
            "num_ctx": _NUM_CTX,
        },
        "stream": False,
    }

    try:
        req = urllib.request.Request(
            f"{OLLAMA_URL}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "TwinType/1.0"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        if "error" in data:
            raise OllamaError(f"Ollama-Fehler: {data['error']}")
        content = data.get("message", {}).get("content", "")
        if not content:
            raise OllamaError("Leere Antwort von Ollama")
        return content

    except urllib.error.HTTPError as e:
        raise OllamaError(f"HTTP {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        raise OllamaError(f"Verbindung fehlgeschlagen: {e.reason}. Läuft Ollama? Starte mit: ollama serve")
    except json.JSONDecodeError:
        raise OllamaError("Ungültige JSON-Antwort von Ollama")


# ---------------------------------------------------------------- Output-Cleaning

_INTRO_PATTERNS = [
    r"^Hier ist.*?:\s*",
    r"^Klar,\s*",
    r"^Natürlich.*?:\s*",
    r"^Sicher.*?:\s*",
    r"^Gerne[.,!]?\s*",
]


def _clean_output(text: str) -> str:
    """Entfernt Intro-Marker, wandelt ß → ss (Schweizer Norm), trimmt Quotes."""
    text = text.strip()
    for pattern in _INTRO_PATTERNS:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)
    text = text.replace("ß", "ss")
    return text.strip().strip('"\u201c\u201d\u201e').strip()


# ---------------------------------------------------------------- Public API

def personify(text: str, profile: dict) -> dict:
    """Schreibt einen Text im Stil eines Profils um (Inhalt bleibt exakt erhalten).

    Returns:
        {"success": bool, "text": str | None, "message": str}
    """
    if not text.strip():
        return {"success": False, "text": None, "message": "Text ist leer"}
    if len(text) > 2000:
        return {"success": False, "text": None, "message": "Text zu lang (max. 2000 Zeichen)"}

    guidance = profile.get("guidance", "")
    examples = profile.get("examples", [])
    if not guidance:
        return {"success": False, "text": None, "message": "Profil hat keine Guidance"}
    if not examples:
        return {"success": False, "text": None, "message": "Profil hat keine Beispiele"}

    picked = _pick_examples(examples, text)
    system_prompt = _build_system_prompt(guidance, picked, mode="personify")

    # num_predict skaliert mit Input-Länge (~2 Tokens pro Wort)
    word_count = len(text.split())
    num_predict = min(max(96, int(word_count * 2.0) + 96), _MAX_PREDICT)

    user_prompt = f"Schreibe diesen Text im obigen Stil um:\n\n{text}"

    try:
        result = _generate(system_prompt, user_prompt, temperature=0.3, num_predict=num_predict)
        return {"success": True, "text": _clean_output(result), "message": "OK"}
    except OllamaError as e:
        return {"success": False, "text": None, "message": str(e)}


def create_text(task: str, profile: dict) -> dict:
    """Erstellt einen völlig neuen Text im Stil eines Profils.

    Returns:
        {"success": bool, "text": str | None, "message": str}
    """
    if not task.strip():
        return {"success": False, "text": None, "message": "Auftrag ist leer"}
    if len(task) > 500:
        return {"success": False, "text": None, "message": "Auftrag zu lang (max. 500 Zeichen)"}

    guidance = profile.get("guidance", "")
    examples = profile.get("examples", [])
    if not guidance or not examples:
        return {"success": False, "text": None, "message": "Profil unvollständig (Guidance/Beispiele fehlen)"}

    picked = _pick_examples(examples, task)
    system_prompt = _build_system_prompt(guidance, picked, mode="create")
    user_prompt = f"Auftrag: {task}"

    try:
        result = _generate(system_prompt, user_prompt, temperature=0.7, num_predict=768)
        return {"success": True, "text": _clean_output(result), "message": "OK"}
    except OllamaError as e:
        return {"success": False, "text": None, "message": str(e)}
