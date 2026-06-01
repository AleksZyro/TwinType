from __future__ import annotations

import streamlit as st

from src.importer import (
    group_messages,
    parse_discord_csv,
    parse_discord_json,
    parse_discord_zip,
    parse_whatsapp_export,
)
from src.model import generate_text, personify_text_locally
from src.profile_analyzer import analyze_profile
from src.storage import (
    ensure_data_files,
    load_profile,
    load_training_texts,
    save_profile,
    save_training_text,
    save_training_texts,
)


st.set_page_config(
    page_title="TwinType",
    page_icon="T",
    layout="wide",
)

ensure_data_files()

if "training_status" not in st.session_state:
    st.session_state.training_status = "Bereit"

if "last_personified_text" not in st.session_state:
    st.session_state.last_personified_text = ""


def main() -> None:
    st.title("TwinType")
    st.caption("Lokale App für Trainingsdaten, Schreibprofil und persönlichen Schreibstil")

    page = st.sidebar.radio(
        "Bereich auswählen",
        [
            "Trainingsdaten",
            "Training / Profil",
            "Personifizieren",
            "Neuer Text",
            "Testauswertung",
        ],
    )

    if page == "Trainingsdaten":
        show_training_data_page()
    elif page == "Training / Profil":
        show_training_page()
    elif page == "Personifizieren":
        show_personify_page()
    elif page == "Neuer Text":
        show_new_text_page()
    else:
        show_test_page()


def show_training_data_page() -> None:
    st.header("Trainingsdaten")
    st.write("Hier werden eigene Beispieltexte lokal gespeichert.")

    text_type = st.selectbox(
        "Textart",
        ["Aufsatz", "Nachricht", "Notiz"],
    )
    text = st.text_area(
        "Beispieltext",
        height=180,
        placeholder="Füge hier einen eigenen Beispieltext ein.",
    )

    if st.button("Text speichern", type="primary"):
        if not text.strip():
            st.warning("Bitte gib zuerst einen Beispieltext ein.")
        else:
            save_training_text(text, text_type)
            st.success("Der Beispieltext wurde lokal gespeichert.")

    show_import_section()
    show_saved_training_texts()


def show_import_section() -> None:
    st.divider()
    st.subheader("WhatsApp oder Discord importieren")
    show_import_tutorial()

    source = st.selectbox(
        "Quelle",
        ["WhatsApp (.txt)", "Discord Datenpaket (.zip)", "Discord (.csv)", "Discord (.json)"],
    )
    participant = st.text_input(
        "Name filtern",
        placeholder="Optional: eigener WhatsApp- oder Discord-Name",
    )
    group_size = st.number_input(
        "Nachrichten pro Trainingsblock",
        min_value=1,
        max_value=20,
        value=5,
        step=1,
    )

    uploaded_file = st.file_uploader(
        "Export-Datei hochladen",
        type=["txt", "zip", "csv", "json"],
    )

    if not uploaded_file:
        st.info("WhatsApp kann als Chat-Export im TXT-Format importiert werden. Discord funktioniert mit CSV- oder JSON-Exporten.")
        return

    file_bytes = uploaded_file.getvalue()
    file_text = file_bytes.decode("utf-8-sig", errors="replace")

    if source.startswith("WhatsApp"):
        messages = parse_whatsapp_export(file_text, participant)
        import_source = "WhatsApp"
    elif source == "Discord Datenpaket (.zip)":
        messages = parse_discord_zip(file_bytes, participant)
        import_source = "Discord"
    elif source == "Discord (.csv)":
        messages = parse_discord_csv(file_text, participant)
        import_source = "Discord"
    else:
        messages = parse_discord_json(file_text, participant)
        import_source = "Discord"

    grouped_messages = group_messages(messages, int(group_size))
    st.write(f"Gefundene Nachrichten: {len(messages)}")
    st.write(f"Trainingsblöcke nach Gruppierung: {len(grouped_messages)}")

    if grouped_messages:
        with st.expander("Vorschau"):
            st.write(grouped_messages[0])
    else:
        st.warning("Es wurden keine passenden Nachrichten gefunden. Prüfe Datei, Format oder Namensfilter.")

    if st.button("Importierte Nachrichten speichern"):
        if not grouped_messages:
            st.warning("Es gibt keine Nachrichten zum Speichern.")
        else:
            count = save_training_texts(grouped_messages, "Nachricht", import_source)
            st.success(f"{count} Trainingsblöcke wurden lokal gespeichert.")


def show_import_tutorial() -> None:
    with st.expander("Tutorial: So importierst du WhatsApp- oder Discord-Daten"):
        st.write("**WhatsApp importieren**")
        st.write("So kommst du an die Datei:")
        st.write("1. Öffne WhatsApp auf dem Handy.")
        st.write("2. Tippe auf dein Profil oder öffne die WhatsApp-Einstellungen.")
        st.write("3. Gehe zu `Chats`.")
        st.write("4. Öffne `Chatverlauf`.")
        st.write("5. Tippe auf `Chat exportieren`.")
        st.write("6. Wähle den Chat aus, den du für TwinType verwenden möchtest.")
        st.write("7. Wähle `Ohne Medien`. So wird eine kleine `.txt`-Datei erstellt.")
        st.write("8. Speichere die Datei in `Downloads`, OneDrive oder schicke sie dir selbst.")
        st.write("9. Wähle hier in TwinType bei `Quelle` den Eintrag `WhatsApp (.txt)`.")
        st.write("10. Lade die `.txt`-Datei bei `Export-Datei hochladen` hoch.")
        st.write("11. Trage bei `Name filtern` deinen WhatsApp-Namen ein, wenn nur deine Nachrichten verwendet werden sollen.")
        st.write("12. Klicke auf `Importierte Nachrichten speichern`.")

        st.info("Falls WhatsApp dich nach Medien fragt: Immer `Ohne Medien` wählen. TwinType braucht nur Text.")

        st.write("---")
        st.write("**Discord importieren**")
        st.write("Discord hat keinen einfachen `Chat exportieren`-Knopf wie WhatsApp. Der normale Weg ist das Discord-Datenpaket.")
        st.write("So forderst du es an:")
        st.write("1. Öffne Discord am PC oder im Browser.")
        st.write("2. Klicke unten links auf das Zahnrad für die Benutzereinstellungen.")
        st.write("3. Öffne `Daten & Datenschutz`.")
        st.write("4. Scrolle zu `Fordere deine Daten an` oder `Request your data`.")
        st.write("5. Klicke auf `Daten anfordern`.")
        st.write("6. Wähle bei der Datenanforderung mindestens `Nachrichten` aus.")
        st.write("7. Für TwinType brauchst du nur `Nachrichten`. `Account`, `Aktivitäten`, `Werbung`, `Server` und `Support-Tickets` sind für das Schreibprofil nicht nötig.")
        st.write("8. Klicke danach auf `Meine Daten anfordern`.")
        st.write("9. Warte auf die E-Mail von Discord. Das kann bis zu 30 Tage dauern.")
        st.write("10. Lade das ZIP-Datenpaket aus der E-Mail herunter.")
        st.write("11. Wähle hier in TwinType bei `Quelle` den Eintrag `Discord Datenpaket (.zip)`.")
        st.write("12. Lade die ZIP-Datei bei `Export-Datei hochladen` hoch.")
        st.write("13. Klicke auf `Importierte Nachrichten speichern`.")
        st.info("TwinType sucht im ZIP automatisch nach Discord-Nachrichten-Dateien und importiert daraus den Text.")

        st.write("Wenn du schon eine eigene Discord-CSV oder JSON-Datei hast:")
        st.write("- Wähle `Discord (.csv)` oder `Discord (.json)`.")
        st.write("- Der Nachrichtentext sollte in `content`, `contents`, `message` oder `text` stehen.")
        st.write("- Der Autor kann in `author`, `username`, `name` oder `user` stehen.")

        st.warning("Wichtig: Importiere nur Daten, die du verwenden darfst. Die Datei bleibt lokal in diesem Projekt.")


def show_saved_training_texts() -> None:
    texts = load_training_texts()

    st.subheader("Gespeicherte Texte")
    st.metric("Anzahl", len(texts))

    if not texts:
        st.info("Noch keine Trainingsdaten vorhanden.")
        return

    for entry in reversed(texts):
        source = entry.get("source", "Manuell")
        title = f"{entry.get('id', '?')}. {entry.get('text_type', 'Text')} ({source}) - {entry.get('created_at', '')}"
        with st.expander(title):
            st.write(entry.get("text", ""))


def show_training_page() -> None:
    st.header("Training / Profil")
    texts = load_training_texts()

    col_status, col_count = st.columns(2)
    col_status.metric("Status", st.session_state.training_status)
    col_count.metric("Trainingsdaten", len(texts))

    if len(texts) < 10:
        st.warning("Für das Training werden mindestens 10 Beispieltexte benötigt.")

    if st.button("Training starten", type="primary"):
        if len(texts) < 10:
            st.session_state.training_status = "Fehler"
            st.error("Zu wenige Trainingsdaten. Bitte speichere mindestens 10 Beispieltexte.")
        else:
            st.session_state.training_status = "Training läuft"
            with st.spinner("Schreibprofil wird erstellt..."):
                profile = analyze_profile(texts)
                save_profile(profile)
            st.session_state.training_status = "Schreibprofil erstellt"
            st.success("Das Schreibprofil wurde erfolgreich erstellt.")

    profile = load_profile()
    if profile:
        show_profile(profile)
    else:
        st.info("Es wurde noch kein Schreibprofil erstellt.")


def show_profile(profile: dict) -> None:
    st.subheader("Schreibprofil")

    col_count, col_length, col_formality, col_tone = st.columns(4)
    col_count.metric("Texte", profile.get("text_count", 0))
    col_length.metric("Ø Satzlänge", profile.get("average_sentence_length", 0))
    col_formality.metric("Formalität", profile.get("formality", "-"))
    col_tone.metric("Ton", profile.get("tone", "-"))

    st.write("**Top-10-Wörter**")
    top_words = profile.get("top_words", [])
    if top_words:
        st.table(top_words)
    else:
        st.info("Keine Top-Wörter gefunden.")

    col_starts, col_phrases = st.columns(2)
    with col_starts:
        st.write("**Typische Satzanfänge**")
        sentence_starts = profile.get("sentence_starts", [])
        if sentence_starts:
            for start in sentence_starts:
                st.write(f"- {start}")
        else:
            st.write("Keine Satzanfänge erkannt.")

    with col_phrases:
        st.write("**Typische Formulierungen**")
        phrases = profile.get("typical_phrases", [])
        if phrases:
            for phrase in phrases:
                st.write(f"- {phrase}")
        else:
            st.write("Noch keine typischen Formulierungen erkannt.")


def show_personify_page() -> None:
    st.header("Personifizieren")
    profile = load_profile()

    if not profile:
        st.warning("Erstelle zuerst im Bereich Training / Profil ein Schreibprofil.")
        return

    original_text = st.text_area(
        "Ausgangstext",
        height=180,
        placeholder="Gib hier einen neutralen Text ein.",
    )

    if st.button("Text personifizieren", type="primary"):
        if not original_text.strip():
            st.warning("Bitte gib zuerst einen Ausgangstext ein.")
        else:
            st.session_state.last_personified_text = personify_text_locally(original_text, profile)
            st.success("Der Text wurde lokal mit dem Schreibprofil angepasst.")

    if st.session_state.last_personified_text:
        st.subheader("Ausgabe")
        st.write(st.session_state.last_personified_text)

    with st.expander("Status des lokalen Modells"):
        model_status = generate_text("Test")
        st.write(model_status["message"])


def show_new_text_page() -> None:
    st.header("Neuer Text")
    st.info("Dieser Bereich ist für die nächste Umsetzung vorgesehen.")

    profile = load_profile()
    task = st.text_area(
        "Schreibauftrag",
        height=140,
        placeholder="Zum Beispiel: Schreibe eine kurze Nachricht über mein Wochenende.",
    )

    if st.button("Lokalen Entwurf vorbereiten"):
        if not profile:
            st.warning("Erstelle zuerst ein Schreibprofil.")
        elif not task.strip():
            st.warning("Bitte gib zuerst einen Schreibauftrag ein.")
        else:
            st.write("**Einfacher lokaler Entwurf**")
            st.write(create_simple_draft(task, profile))


def create_simple_draft(task: str, profile: dict) -> str:
    tone = profile.get("tone", "ruhig und sachlich")
    formality = profile.get("formality", "neutral")

    return (
        f"Schreibauftrag: {task.strip()}\n\n"
        f"Der Text soll {tone} wirken und die Formalität ist {formality}. "
        "Die echte Modellgenerierung wird später mit dem lokalen Modell ergänzt."
    )


def show_test_page() -> None:
    st.header("Testauswertung")
    profile = load_profile()

    if not profile:
        st.warning("Erstelle zuerst ein Schreibprofil.")
        return

    top_words = [entry["word"] for entry in profile.get("top_words", [])]
    st.write("**Top-10-Wörter aus dem Schreibprofil**")
    st.write(", ".join(top_words) if top_words else "Keine Top-Wörter vorhanden.")

    output = st.text_area(
        "Output für Vergleich",
        value=st.session_state.last_personified_text,
        height=160,
    )

    if st.button("Output vergleichen"):
        output_lower = output.lower()
        matches = [word for word in top_words if word in output_lower]
        st.metric("Überschneidungen", len(matches))

        if matches:
            st.success("Gefundene Wörter: " + ", ".join(matches))
        else:
            st.info("Keine Überschneidungen gefunden.")


if __name__ == "__main__":
    main()
