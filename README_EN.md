# TwinType - Local AI for Personal Writing Style

[Deutsch](README.md) | **English**

TwinType derives a personal writing style from a user's own example texts and uses it for two workflows:

- **Rewrite existing text** in the "Personifizieren" tab while keeping the original content
- **Generate new text** in the "Neuer Text" tab from a writing task

Core principles: few-shot prompting instead of fine-tuning, fully local execution without a cloud AI service, and modular data sources such as text, PDF, DOCX and WhatsApp exports.

> Module 306 "Kleinprojekte im eigenen Berufsumfeld abwickeln" (IPERKA) · Team: Aleksandar (project lead), Ahmet (implementation/style donor), Pascal, Botond, Andrin (QA)

## What problem does TwinType solve?

Many AI writing tools sound generic and depend on cloud services. TwinType shows, as a school project, how personal example texts can be processed locally and used as style references for rewritten or newly generated text. The focus is privacy, understandable few-shot prompting and a simple UI for testing.

## What does it help with?

- Collect and curate personal writing examples locally
- Rewrite text in the style of an existing profile
- Generate new text from a writing task
- Test PDF, DOCX, text and WhatsApp exports as data sources
- Roughly compare example profile statistics and AI output

## Technology

| Component | Technology |
|---|---|
| UI | Python 3.10+, Streamlit |
| AI model | qwen2.5:7b-instruct-q4_K_M via Ollama (local HTTP) |
| Approach | Few-shot prompting with example filtering |
| File import | PyMuPDF (PDF), python-docx (DOCX) |
| Storage | `data/profiles.json` (local UTF-8 JSON) |

## Installation

Requirements: Python 3.10+, around 5 GB free disk space, Windows/macOS/Linux.

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Install Ollama: https://ollama.com/download

# 3. Download the model once
ollama pull qwen2.5:7b-instruct-q4_K_M

# 4. Verify the model
ollama list
```

## Run

```bash
# Terminal 1: start Ollama
ollama serve

# Terminal 2: start the app
python -m streamlit run app.py
```

The browser opens at:

```text
http://localhost:8501
```

## Usage

1. **Personifizieren** - enter text of up to 2000 characters and rewrite it in a profile style
2. **Neuer Text** - enter a writing task of up to 500 characters and generate new text
3. **Stilbeispiele** - view, edit and delete curated examples
4. **Daten hinzufügen** - extend an existing profile with more text
5. **Profil erstellen** - create a new profile from uploads or pasted text
6. **Testauswertung** - inspect statistics and rough overlap between profile and output

The included `professional` profile contains placeholder examples. Replace them with real writing samples before serious tests.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Ollama läuft nicht" | Start `ollama serve` in a separate terminal |
| "Modell nicht geladen" | Run `ollama pull qwen2.5:7b-instruct-q4_K_M` |
| "Text zu lang" | Keep input below the documented limits |
| First request is slow | Expected: model loading can take 20-30 seconds |

## Scope

- Few-shot prompting, no fine-tuning
- Single-user app, no database
- Fully local, no online AI service
- School project prototype, not a production writing platform

## Repository Metadata Suggestion

- Description: `Local Streamlit app that rewrites or drafts text in a personal writing style using Ollama few-shot prompting.`
- Topics: `python`, `streamlit`, `ollama`, `local-ai`, `few-shot-prompting`, `writing-style`, `school-project`, `privacy`
