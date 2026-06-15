"""TwinType – Lokale KI für persönlichen Schreibstil (Streamlit-UI, 6 Tabs).

Start:  python -m streamlit run app.py
Setzt voraus, dass Ollama lokal läuft (ollama serve) und
qwen2.5:7b-instruct-q4_K_M geladen ist.
"""

import streamlit as st

from src import importer, model, profiles, quality, stats

st.set_page_config(page_title="TwinType", page_icon="✍️", layout="wide")

# ---------------------------------------------------------------- Session State Init
for key in ("res_p", "res_c", "pe_candidates", "pe_raw_text"):
    if key not in st.session_state:
        st.session_state[key] = None

# ---------------------------------------------------------------- Daten laden
all_profiles = profiles.load_profiles()
profile_keys = list(all_profiles.keys())


def profile_label(key: str) -> str:
    return all_profiles[key].get("name", key)


# ---------------------------------------------------------------- Sidebar: Status
with st.sidebar:
    st.title("TwinType")
    st.caption("Lokale KI für persönlichen Schreibstil")

    status = model.get_model_status()
    if status["available"] and status["loaded_model"]:
        st.success(f"Ollama: bereit ({model.OLLAMA_MODEL})")
    elif status["available"]:
        st.warning(status["message"])
    else:
        st.error(status["message"])

    st.metric("Profile", len(profile_keys))


# ---------------------------------------------------------------- Tabs
tab_personify, tab_create, tab_examples, tab_add, tab_new_profile, tab_eval = st.tabs([
    "Personifizieren", "Neuer Text", "Stilbeispiele",
    "Daten hinzufügen", "Profil erstellen", "Testauswertung",
])


# ================================================================ Tab 1: Personifizieren
with tab_personify:
    st.subheader("Personifizieren")
    st.caption("Schreibt einen bestehenden Text in deinem Stil um – Inhalt bleibt exakt erhalten.")

    if not profile_keys:
        st.warning("Keine Profile verfügbar. Erstelle eines im Tab 'Profil erstellen'.")
    else:
        p_key = st.selectbox("Profil", profile_keys, format_func=profile_label, key="sel_p")
        input_text = st.text_area("Gib einen Text ein (max. 2000 Zeichen):", height=250, key="input_p")

        if st.button("Personifizieren", type="primary", key="btn_p"):
            if not input_text.strip():
                st.error("Text ist leer.")
            else:
                with st.spinner("Ollama generiert... (4–30 Sekunden)"):
                    result = model.personify(input_text, all_profiles[p_key])
                if result["success"]:
                    st.session_state["res_p"] = result["text"]
                else:
                    st.session_state["res_p"] = None
                    st.error(result["message"])

        # Gotcha 1: Ergebnis VOR Widget in session_state schreiben, kein value= nutzen
        if st.session_state.get("res_p"):
            st.text_area("Ergebnis", value=st.session_state["res_p"], height=200,
                         key=f"out_p_{hash(st.session_state['res_p'])}", disabled=True)


# ================================================================ Tab 2: Neuer Text
with tab_create:
    st.subheader("Neuer Text")
    st.caption("Generiert einen völlig neuen Text in deinem Stil aus einem Schreibauftrag.")

    if not profile_keys:
        st.warning("Keine Profile verfügbar. Erstelle eines im Tab 'Profil erstellen'.")
    else:
        c_key = st.selectbox("Profil", profile_keys, format_func=profile_label, key="sel_c")
        task_text = st.text_area(
            "Was soll ich schreiben? (max. 500 Zeichen)",
            height=130, key="input_c",
            placeholder="z.B. Schreibe eine höfliche Mail an einen Lehrer, dass ich die Abgabe 1 Tag später machen muss.",
        )

        if st.button("Generieren", type="primary", key="btn_c"):
            if not task_text.strip():
                st.error("Auftrag ist leer.")
            else:
                with st.spinner("Ollama generiert... (4–30 Sekunden)"):
                    result = model.create_text(task_text, all_profiles[c_key])
                if result["success"]:
                    st.session_state["res_c"] = result["text"]
                else:
                    st.session_state["res_c"] = None
                    st.error(result["message"])

        if st.session_state.get("res_c"):
            st.text_area("Ergebnis", value=st.session_state["res_c"], height=200,
                         key=f"out_c_{hash(st.session_state['res_c'])}", disabled=True)


# ================================================================ Tab 3: Stilbeispiele
with tab_examples:
    st.subheader("Stilbeispiele")
    st.caption("Beispiele ansehen, bearbeiten oder löschen (manuelle Kuration).")

    if not profile_keys:
        st.warning("Keine Profile verfügbar.")
    else:
        e_key = st.selectbox("Profil", profile_keys, format_func=profile_label, key="sel_e")
        examples = all_profiles[e_key].get("examples", [])
        s = stats.profile_stats(examples)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Beispiele", s["num_examples"])
        col2.metric("Wörter gesamt", s["total_words"])
        col3.metric("Ø Wörter/Satz", s["avg_sentence_len"])
        col4.metric("Ø Zeichen/Wort", s["avg_word_len"])

        st.divider()

        edited = []
        delete_index = None
        for i, ex in enumerate(examples):
            col_text, col_del = st.columns([10, 1])
            new_text = col_text.text_area(
                f"Beispiel {i + 1}", value=ex, height=80, key=f"ex_{e_key}_{i}"
            )
            edited.append(new_text)
            if col_del.button("🗑", key=f"del_{e_key}_{i}", help="Beispiel löschen"):
                delete_index = i

        if delete_index is not None:
            remaining = [ex for i, ex in enumerate(edited) if i != delete_index]
            profiles.update_examples(e_key, remaining)
            st.rerun()

        if examples and st.button("Änderungen speichern", key="btn_save_ex"):
            cleaned = [t.strip() for t in edited if t.strip()]
            profiles.update_examples(e_key, cleaned)
            st.success("Gespeichert!")
            st.rerun()


# ================================================================ Tab 4: Daten hinzufügen
with tab_add:
    st.subheader("Daten hinzufügen")
    st.caption("Fügt einem bestehenden Profil weitere Beispiele hinzu.")

    if not profile_keys:
        st.warning("Keine Profile verfügbar. Erstelle zuerst eines im Tab 'Profil erstellen'.")
    else:
        a_key = st.selectbox("Profil", profile_keys, format_func=profile_label, key="sel_a")
        add_text = st.text_area("Text direkt eingeben:", height=250, key="input_a")
        add_mode = st.radio(
            "Modus", ["Als ein Beispiel", "In Absätze aufteilen"],
            key="radio_a", horizontal=True,
        )

        if st.button("Hinzufügen", type="primary", key="btn_a"):
            if not add_text.strip():
                st.error("Text ist leer.")
            else:
                if add_mode == "Als ein Beispiel":
                    new_examples = [add_text.strip()]
                else:
                    new_examples = importer.split_into_examples(add_text, mode="paragraph")

                if not new_examples:
                    st.error("Keine verwertbaren Beispiele gefunden (min. 40 Zeichen).")
                else:
                    combined = quality.deduplicate(
                        all_profiles[a_key].get("examples", []) + new_examples
                    )
                    added = len(combined) - len(all_profiles[a_key].get("examples", []))
                    profiles.update_examples(a_key, combined)
                    st.success(f"{added} neue(s) Beispiel(e) hinzugefügt.")
                    st.rerun()


# ================================================================ Tab 5: Profil erstellen
with tab_new_profile:
    st.subheader("Profil erstellen")
    st.caption("Neues Schreibstil-Profil aus Datei-Upload oder eingefügtem Text (auch WhatsApp-Export).")

    np_name = st.text_input("Profil-Name:", key="np_name", placeholder="z.B. Professionell (Ahmet)")
    np_desc = st.text_area("Beschreibung:", height=70, key="np_desc",
                           placeholder="z.B. Höflich, natürlich, schul- und arbeitsgeeignet.")
    np_guidance = st.text_area(
        "Stil-Anweisung (Guidance):", height=120, key="np_guidance",
        placeholder="z.B. Schreibe höflich, klar und natürlich auf Hochdeutsch. Sie-Form bei Unbekannten. Mittellange Sätze. Kein Slang.",
    )

    st.divider()

    uploaded = st.file_uploader("Daten hochladen:", type=["txt", "md", "pdf", "docx"], key="np_upload")
    pasted = st.text_area("Oder Text einfügen (WhatsApp-Export oder Fliesstext):", height=200, key="np_paste")

    raw_text = ""
    if uploaded is not None:
        raw_text = importer.extract_text(uploaded.name, uploaded.getvalue())
    elif pasted.strip():
        raw_text = pasted

    wa_sender = None
    use_quality_filter = True
    if raw_text:
        is_wa = importer.is_whatsapp_export(raw_text)
        if is_wa:
            _, senders = importer.parse_whatsapp(raw_text)
            st.info("WhatsApp-Export erkannt.")
            wa_sender = st.selectbox("Wessen Nachrichten extrahieren?", senders, key="np_sender")
            use_quality_filter = st.checkbox(
                "Qualitätsfilter anwenden (professioneller Ton)", value=False, key="np_qf_wa"
            )
        else:
            use_quality_filter = st.checkbox(
                "Qualitätsfilter anwenden (professioneller Ton)", value=True, key="np_qf"
            )

        if st.button("Beispiele extrahieren", type="primary", key="btn_extract"):
            with st.spinner("Extrahiere und filtere Beispiele..."):
                if is_wa and wa_sender:
                    candidates = importer.whatsapp_examples(raw_text, wa_sender)
                else:
                    candidates = importer.split_into_examples(raw_text, mode="paragraph")
                if use_quality_filter:
                    candidates = quality.filter_examples(candidates)
                else:
                    candidates = quality.deduplicate(
                        [c for c in candidates if len(c.strip()) >= importer.MIN_CHARS]
                    )
            if not candidates:
                st.session_state["pe_candidates"] = None
                st.error("Keine verwertbaren Beispiele gefunden.")
            else:
                st.session_state["pe_candidates"] = candidates[:150]  # UI-Performance-Cap
                if len(candidates) > 150:
                    st.warning(f"{len(candidates)} Kandidaten gefunden – auf 150 begrenzt.")

    # Review-UI
    candidates = st.session_state.get("pe_candidates")
    if candidates:
        st.divider()
        st.markdown(f"**Review: {len(candidates)} Kandidaten** – wähle, welche du behalten willst.")

        kept_flags = []
        for i, cand in enumerate(candidates):
            col_cb, col_txt = st.columns([1, 11])
            keep = col_cb.checkbox("behalten", value=True, key=f"keep_{i}", label_visibility="collapsed")
            col_txt.markdown(f"`{i + 1}.` {cand}")
            kept_flags.append(keep)

        kept = [c for c, k in zip(candidates, kept_flags) if k]
        st.markdown(f"**{len(kept)} Beispiele ausgewählt** (empfohlen: mindestens 10)")

        if st.button("Profil speichern", type="primary", key="btn_save_profile"):
            if not np_name.strip():
                st.error("Profil-Name fehlt.")
            elif not np_guidance.strip():
                st.error("Stil-Anweisung (Guidance) fehlt.")
            elif not kept:
                st.error("Keine Beispiele ausgewählt.")
            else:
                key = np_name.strip().lower().replace(" ", "_")
                profiles.save_profile(key, np_name.strip(), np_desc.strip(), np_guidance.strip(), kept)
                st.session_state["pe_candidates"] = None
                st.success(f"Profil '{np_name}' mit {len(kept)} Beispielen gespeichert! Alle Tabs sind jetzt aktiv.")
                st.rerun()


# ================================================================ Tab 6: Testauswertung
with tab_eval:
    st.subheader("Testauswertung")
    st.caption("Schreibprofil-Statistik (6 Merkmale) und Output-Vergleich.")

    if not profile_keys:
        st.warning("Keine Profile verfügbar.")
    else:
        t_key = st.selectbox("Profil", profile_keys, format_func=profile_label, key="sel_t")
        examples = all_profiles[t_key].get("examples", [])
        s = stats.profile_stats(examples)

        col1, col2 = st.columns(2)
        col1.metric("Beispiele", s["num_examples"])
        col2.metric("Wörter gesamt", s["total_words"])
        col3, col4 = st.columns(2)
        col3.metric("Ø Wörter pro Satz", s["avg_sentence_len"])
        col4.metric("Ø Zeichen pro Wort", s["avg_word_len"])
        st.metric("Formalitäts-Score (Ø)", s["formality"])

        st.divider()
        st.markdown("**Top 10 charakteristische Wörter:**")
        if s["top_words"]:
            st.table([{"Wort": w, "Häufigkeit": c} for w, c in s["top_words"]])
        else:
            st.info("Keine Wörter gefunden.")

        st.divider()
        st.markdown("**Output-Vergleich:** Füge einen generierten Text ein, um die Wort-Überschneidung mit den Top-10-Wörtern des Profils zu messen.")
        cmp_text = st.text_area("Generierter Text:", height=130, key="cmp_text")

        if st.button("Vergleichen", key="btn_cmp"):
            if not cmp_text.strip():
                st.error("Text ist leer.")
            else:
                pct = stats.overlap_percent(cmp_text, examples)
                st.metric("Überschneidung mit Top-10", f"{pct}%")
