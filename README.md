# TwinType
Lokale KI für persönlichen Schreibstil.

TwinType ist ein Schulprojekt im Modul 306 - Kleinprojekte im eigenen Berufsumfeld abwickeln. Ziel ist eine lokale KI-Anwendung, die aus eigenen Beispieltexten einen persönlichen Schreibstil ableitet und danach neue Texte in diesem Stil erzeugen oder bestehende Texte entsprechend umformulieren kann.

**Projektidee**
Die Anwendung soll private Texte lokal verarbeiten, ohne sie an externe Online-KI-Dienste zu senden. Nutzerinnen und Nutzer können eigene Texte wie Notizen, Nachrichten oder Aufsätze als Trainingsdaten hinterlegen. Auf dieser Basis erstellt TwinType ein einfaches Schreibprofil und nutzt es für neue Ausgaben.

**Geplanter Nutzen:**

- persönlichen Schreibstil aus Beispieltexten ableiten

- neue Texte im eigenen Stil erzeugen

- vorhandene Texte "personifizieren"

- lokale und datenschutzfreundliche Verarbeitung

- einfache Testauswertung für den Vergleich von Trainingsdaten und Output


**Geplanter Funktionsumfang:**

- mindestens 10 Beispieltexte erfassen und lokal speichern

- mindestens 3 verschiedene Textarten verwenden

- Profilerstellung bzw. Training starten und Status anzeigen

- verständliche Fehlermeldung bei Problemen anzeigen

- Schreibprofil mit Merkmalen wie Wortschatz, Ton, Satzlänge und Formalität erstellen

- neutralen Text in den gelernten Stil umformulieren

- neuen Text im gelernten Stil generieren

- Top-10 häufige Wörter aus den Trainingsdaten anzeigen

- generierten Output mit dem Trainingswortschatz vergleichen


**Geplante Technologien:**

- Python

- Streamlit für die lokale Oberfläche

- kleines lokales Sprachmodell, aktuell geplant: Gemma 3 4B Instruct

- lokale Speicherung über Dateien oder kleine lokale Datenbank


**Projektstatus:**
Das Projekt befindet sich aktuell im Übergang von Planen und Entscheiden zu Realisieren.

Bereits ausgearbeitet:

**Projektantrag:**

- Anforderungsanalyse

- Zeitplan und Arbeitsjournal

- Planung mit Testkonzept und Systemdiagramm

- Technologieentscheid mit Präferenzmatrix und Nutzwertanalyse


Die eigentliche Anwendungsimplementierung wird im nächsten Projektschritt aufgebaut.

**Systemüberblick:**

Das geplante System besteht aus:

- einer lokalen Benutzeroberfläche

- lokal gespeicherten Trainingsdaten

- einem einfachen Schreibprofil

- einem lokalen Sprachmodell

- Ausgaben für Personifizieren, Neuer Text und Testauswertung


**Dokumentation im Repository
Bisher erzeugte Projektartefakte:**

LA 306 7707 Planen

LA 306 7708 Entscheiden


**Datenschutz und Abgrenzung
Wichtige Projektprinzipien:**

- keine Cloud-Hauptlösung

- keine externe Online-KI als Hauptverarbeitung

- kein Login-System

- keine Mehrbenutzerverwaltung

- keine vollständige Neuentwicklung eines eigenen Sprachmodells


**Team:**
Projekt TwinType wird in der Gruppe Paper Plane bearbeitet.


Aleksandar Nikolić

Pascal Wiget

Botond Csereklye

Andrin Maag

Ahmet Faruk Ilhan

Hinweis zum RepositoryDieses Repository wurde erst nach den ersten Planungsunterlagen erstellt. Deshalb liegen aktuell vor allem Dokumentation, Planungsnachweise und generierte Artefakte vor. Der Quellcode der eigentlichen Anwendung wird mit der Realisierungsphase schrittweise ergänzt.
