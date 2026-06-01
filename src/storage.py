from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
TRAINING_FILE = DATA_DIR / "training_texts.json"
PROFILE_FILE = DATA_DIR / "profile.json"


def ensure_data_files() -> None:
    DATA_DIR.mkdir(exist_ok=True)

    if not TRAINING_FILE.exists():
        TRAINING_FILE.write_text("[]", encoding="utf-8")

    if not PROFILE_FILE.exists():
        PROFILE_FILE.write_text("{}", encoding="utf-8")


def _read_json(path: Path, fallback):
    ensure_data_files()

    try:
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            return fallback
        return json.loads(content)
    except (json.JSONDecodeError, OSError):
        return fallback


def _write_json(path: Path, data) -> None:
    ensure_data_files()
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_training_texts() -> list[dict]:
    data = _read_json(TRAINING_FILE, [])
    if isinstance(data, list):
        return data
    return []


def save_training_text(text: str, text_type: str, source: str = "Manuell") -> dict:
    texts = load_training_texts()
    entry = {
        "id": len(texts) + 1,
        "text_type": text_type,
        "source": source,
        "text": text.strip(),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    texts.append(entry)
    _write_json(TRAINING_FILE, texts)
    return entry


def save_training_texts(entries: list[str], text_type: str, source: str) -> int:
    texts = load_training_texts()
    start_id = len(texts) + 1

    for index, text in enumerate(entries):
        if not text.strip():
            continue

        texts.append(
            {
                "id": start_id + index,
                "text_type": text_type,
                "source": source,
                "text": text.strip(),
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
        )

    _write_json(TRAINING_FILE, texts)
    return len(entries)


def save_profile(profile: dict) -> None:
    _write_json(PROFILE_FILE, profile)


def load_profile() -> dict:
    profile = _read_json(PROFILE_FILE, {})
    if isinstance(profile, dict):
        return profile
    return {}
