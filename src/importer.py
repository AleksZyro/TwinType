from __future__ import annotations

import csv
import io
import json
import re
import zipfile


WHATSAPP_LINE = re.compile(
    r"^(?:\[)?\d{1,2}[./]\d{1,2}[./]\d{2,4},?\s+\d{1,2}:\d{2}(?::\d{2})?(?:\])?\s+-?\s*(?P<name>[^:]+):\s*(?P<text>.+)$"
)


def parse_whatsapp_export(file_text: str, participant: str = "") -> list[str]:
    messages = []
    current_message = None
    wanted_name = participant.strip().lower()

    for line in file_text.splitlines():
        line = line.strip()
        if not line:
            continue

        match = WHATSAPP_LINE.match(line)
        if match:
            if current_message:
                messages.append(current_message)

            name = match.group("name").strip()
            text = match.group("text").strip()

            if wanted_name and wanted_name not in name.lower():
                current_message = None
            else:
                current_message = text
        elif current_message:
            current_message += " " + line

    if current_message:
        messages.append(current_message)

    return _clean_messages(messages)


def parse_discord_csv(file_text: str, participant: str = "") -> list[str]:
    reader = csv.DictReader(io.StringIO(file_text))
    messages = []
    wanted_name = participant.strip().lower()

    for row in reader:
        lowered = {key.lower(): value for key, value in row.items() if key}
        author = _first_value(lowered, ["author", "username", "name", "user"])
        text = _first_value(lowered, ["content", "contents", "message", "text"])

        if wanted_name and author and wanted_name not in author.lower():
            continue
        messages.append(text)

    return _clean_messages(messages)


def parse_discord_json(file_text: str, participant: str = "") -> list[str]:
    try:
        data = json.loads(file_text)
    except json.JSONDecodeError:
        return []

    if isinstance(data, dict):
        data = data.get("messages", [])

    if not isinstance(data, list):
        return []

    messages = []
    wanted_name = participant.strip().lower()

    for item in data:
        if not isinstance(item, dict):
            continue

        author = _read_author(item)
        text = str(item.get("content") or item.get("contents") or item.get("message") or item.get("text") or "")

        if wanted_name and author and wanted_name not in author.lower():
            continue
        messages.append(text)

    return _clean_messages(messages)


def parse_discord_zip(file_bytes: bytes, participant: str = "") -> list[str]:
    messages = []

    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
            for name in archive.namelist():
                lower_name = name.lower()
                if not lower_name.endswith(".csv"):
                    continue
                if "message" not in lower_name:
                    continue

                with archive.open(name) as file:
                    file_text = file.read().decode("utf-8-sig", errors="replace")
                    messages.extend(parse_discord_csv(file_text, participant))
    except zipfile.BadZipFile:
        return []

    return messages


def group_messages(messages: list[str], group_size: int = 5) -> list[str]:
    grouped = []
    current_group = []

    for message in messages:
        current_group.append(message)
        if len(current_group) >= group_size:
            grouped.append("\n".join(current_group))
            current_group = []

    if current_group:
        grouped.append("\n".join(current_group))

    return grouped


def _first_value(row: dict, keys: list[str]) -> str:
    for key in keys:
        value = row.get(key)
        if value:
            return str(value).strip()
    return ""


def _read_author(item: dict) -> str:
    author = item.get("author") or item.get("user") or item.get("username") or item.get("name") or ""
    if isinstance(author, dict):
        return str(author.get("name") or author.get("username") or author.get("global_name") or "")
    return str(author)


def _clean_messages(messages: list[str]) -> list[str]:
    cleaned = []

    for message in messages:
        text = str(message).strip()
        if not text:
            continue
        if text in {"<Medien ausgeschlossen>", "<Media omitted>", "[Attachment]"}:
            continue
        if text.startswith("http") and " " not in text:
            continue
        if len(text) < 20:
            continue
        cleaned.append(text)

    return cleaned
