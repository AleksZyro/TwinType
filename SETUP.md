# Setup

## 1. Ollama installieren

Download: **https://ollama.com/download**

Windows-Installer herunterladen und ausführen.

## 2. Modell herunterladen

```bash
ollama pull qwen2.5:7b-instruct-q4_K_M
```

Einmalig, ca. 4.7 GB – dauert je nach Verbindung 5–15 Minuten.

## 3. Python-Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

## 4. App starten

**Terminal 1** – Ollama starten (muss laufen, solange du die App nutzt):

```bash
ollama serve
```

**Terminal 2** – App starten:

```bash
python -m streamlit run app.py
```

Browser öffnet sich automatisch auf `http://localhost:8501`
