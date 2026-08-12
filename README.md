# TwinType – Lokale KI für persönlichen Schreibstil

**Deutsch** | [English](README_EN.md)

TwinType leitet aus eigenen Beispieltexten den persönlichen Schreibstil ab und nutzt ihn, um:

- **Bestehende Texte umzuschreiben** (Tab "Personifizieren") – Inhalt bleibt exakt erhalten
- **Neue Texte zu generieren** (Tab "Neuer Text") – aus einem Schreibauftrag

**Kernprinzipien:** Few-Shot-Prompting (kein Fine-Tuning), vollständig lokal (kein Cloud, Datenschutz), modulare Datenquellen (Text, PDF, DOCX, WhatsApp-Export).

> Modul 306 "Kleinprojekte im eigenen Berufsumfeld abwickeln" (IPERKA) · Team: Aleksandar (PL), Ahmet (Implementierung/Stil-Spender), Pascal, Botond, Andrin (QS)

## Welches Problem löst TwinType?

Viele KI-Schreibtools klingen generisch und brauchen Cloud-Dienste. TwinType zeigt als Schulprojekt, wie man eigene Beispieltexte lokal auswerten und als Stilreferenz für neue oder umgeschriebene Texte verwenden kann. Der Fokus liegt auf Datenschutz, nachvollziehbarem Few-Shot-Prompting und einer einfachen Oberfläche für Tests.

## Wobei hilft es?

- eigene Schreibbeispiele lokal sammeln und kuratieren
- Texte im Stil eines vorhandenen Profils umschreiben
- neue Texte anhand eines Schreibauftrags erzeugen
- PDF-, DOCX-, Text- und WhatsApp-Exports als Datenquelle testen
- Unterschiede zwischen Beispielprofil und KI-Ausgabe grob auswerten

## Technologie

| Komponente | Technologie |
|---|---|
| UI | Python 3.10+, Streamlit |
| KI-Modell | qwen2.5:7b-instruct-q4_K_M via Ollama (lokal, HTTP) |
| Ansatz | Few-Shot-Prompting mit Beispiel-Filterung |
| Datei-Import | PyMuPDF (PDF), python-docx (DOCX) |
| Speicherung | data/profiles.json (lokal, UTF-8) |

## Installation

**Voraussetzungen:** Python 3.10+, ~5 GB freier Speicher, Windows/Mac/Linux

```bash
# 1. Python-Dependencies
pip install -r requirements.txt

# 2. Ollama installieren: https://ollama.com/download

# 3. Modell herunterladen (4.7 GB, einmalig)
ollama pull qwen2.5:7b-instruct-q4_K_M

# 4. Verifizieren
ollama list
```

## Starten

```bash
# Terminal 1: Ollama starten
ollama serve

# Terminal 2: App starten
python -m streamlit run app.py
```

Browser öffnet sich auf http://localhost:8501.

## Bedienung (6 Tabs)

1. **Personifizieren** – Text eingeben (max. 2000 Zeichen) → wird im Profil-Stil umgeschrieben
2. **Neuer Text** – Schreibauftrag eingeben (max. 500 Zeichen) → neuer Text im Stil
3. **Stilbeispiele** – Beispiele ansehen, bearbeiten, löschen (manuelle Kuration)
4. **Daten hinzufügen** – Bestehendes Profil mit weiteren Texten ergänzen
5. **Profil erstellen** – Neues Profil aus Datei-Upload oder Text (WhatsApp-Format wird automatisch erkannt, Sender wählbar)
6. **Testauswertung** – Statistik (Beispiele, Wörter, Ø-Satzlänge, Ø-Wortlänge, Formalität, Top-10-Wörter) und Output-Vergleich (% Überschneidung)

**Hinweis:** Das mitgelieferte Profil "professional" enthält Platzhalter-Beispiele. Ersetze sie mit echten Texten (mind. 10 diverse Beispiele aus mind. 3 Textarten: Mail, Aufsatz, Chat).

## Troubleshooting

| Problem | Lösung |
|---|---|
| "Ollama läuft nicht" | `ollama serve` in separatem Terminal starten |
| "Modell nicht geladen" | `ollama pull qwen2.5:7b-instruct-q4_K_M` |
| "Text zu lang" | Max. 2000 Zeichen (Personifizieren) / 500 (Neuer Text) |
| Erste Anfrage sehr langsam | Normal: 20–30 s (Modell-Laden), danach 4–15 s |

## Abgrenzung

- Few-Shot-Prompting, **kein** Fine-Tuning
- Single-User, keine Datenbank (JSON-Datei)
- Vollständig lokal, keine Online-KI – alle Daten bleiben auf dem Gerät
- Schulprojekt-Prototyp, keine produktive Schreibplattform

## Repository-Metadaten Vorschlag

- Description: `Local Streamlit app that rewrites or drafts text in a personal writing style using Ollama few-shot prompting.`
- Topics: `python`, `streamlit`, `ollama`, `local-ai`, `few-shot-prompting`, `writing-style`, `school-project`, `privacy`
