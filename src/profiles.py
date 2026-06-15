"""Profile I/O – Laden und Speichern von Schreibstil-Profilen (data/profiles.json)."""

import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PROFILES_PATH = DATA_DIR / "profiles.json"


def load_profiles() -> dict:
    """Lädt alle Profile aus data/profiles.json. Gibt {} zurück, wenn keine Datei existiert."""
    if not PROFILES_PATH.exists():
        return {}
    try:
        with open(PROFILES_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def _write(profiles: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(PROFILES_PATH, "w", encoding="utf-8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)


def save_profile(key: str, name: str, description: str, guidance: str, examples: list[str]) -> None:
    """Erstellt oder aktualisiert ein Profil und schreibt profiles.json."""
    profiles = load_profiles()
    profiles[key] = {
        "name": name,
        "description": description,
        "guidance": guidance,
        "examples": examples,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }
    _write(profiles)


def update_examples(key: str, examples: list[str]) -> None:
    """Ersetzt nur die Beispiele eines bestehenden Profils."""
    profiles = load_profiles()
    if key not in profiles:
        raise KeyError(f"Profil '{key}' existiert nicht")
    profiles[key]["examples"] = examples
    profiles[key]["updated_at"] = datetime.now().isoformat(timespec="seconds")
    _write(profiles)


def delete_profile(key: str) -> None:
    """Löscht ein Profil."""
    profiles = load_profiles()
    if key in profiles:
        del profiles[key]
        _write(profiles)
