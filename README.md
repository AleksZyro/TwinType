# TwinType

TwinType ist eine lokale Streamlit-Anwendung zur Analyse eines persönlichen Schreibstils.

## Funktionen

- Beispieltexte lokal erfassen und speichern
- WhatsApp- und Discord-Exporte importieren
- Schreibprofil aus Trainingsdaten erstellen
- Top-10-Wörter, Satzlänge, Ton und Formalität anzeigen
- Text anhand des Schreibprofils einfach anpassen
- Output mit dem Schreibprofil vergleichen

## Installation

```bash
pip install -r requirements.txt
```

## Start

```bash
streamlit run app.py
```

## Lokale Speicherung

Die Daten werden lokal im Projektordner gespeichert:

```text
data/training_texts.json
data/profile.json
```

## Projektstruktur

```text
app.py
requirements.txt
README.md
data/
  training_texts.json
  profile.json
src/
  storage.py
  profile_analyzer.py
  importer.py
  model.py
```

## Hinweise zum Import

Für WhatsApp wird ein Chat-Export ohne Medien als `.txt` verwendet.

Für Discord kann ein offizielles Datenpaket als `.zip` importiert werden. TwinType sucht darin nach Nachrichten-Dateien.

