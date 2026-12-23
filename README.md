# Case Study II – Geräteverwaltung an einer Hochschule

Webanwendung zur Verwaltung von Hochschulgeräten (z. B. 3D-Drucker, Laser-Cutter und Beamer) sowie deren verantwortlichen Nutzern.

Die Anwendung ermöglicht Administratoren, Geräte und Nutzer zu verwalten, Reservierungen durchzuführen und Wartungstermine zu planen.

## Teammitglieder

- Louis Hentschel
- Julian Hrubesch

## Funktionen
### Geräteverwaltung
- Geräte anlegen, bearbeiten und anzeigen
- Eindeutige Inventarnummern verwalten
- Verantwortliche Nutzer zuweisen
- Wartungsinformationen hinterlegen
- Geräte aktivieren und verwalten

### Nutzerverwaltung
- Nutzer anlegen und anzeigen
- Nutzerinformationen speichern
- Nutzer Geräten zuordnen

### Reservierungsverwaltung
- Geräte für bestimmte Zeiträume reservieren
- Verfügbarkeit prüfen
- Überschneidungen von Reservierungen verhindern
- Reservierungen löschen
- FIFO-Warteliste für belegte Geräte (im Arbeitsspeicher während der Laufzeit)

### Wartungsverwaltung
- Wartungsintervalle pro Gerät festlegen
- Nächste Wartungstermine berechnen
- Wartungstermine verschieben
- Wartungskosten pro Quartal berechnen
- End of Life eines Geräts berücksichtigen

---

## Projektstruktur und Architektur

Das Projekt folgt einer 3-Schichten-Architektur.

1. **User Interface:** Streamlit-Oberfläche zur Interaktion mit dem Benutzer.
2. **Business Logic:** Python-Klassen zur Verarbeitung der Anwendungslogik.
3. **Data Access:** Datenbankzugriff über TinyDB zur lokalen Speicherung.

### Dateistruktur

AuD_Case_Study_I/
│
├── main.py
├── main_session_state.py
│
├── ui_dashboard.py
├── ui_device.py
├── ui_user.py
├── ui_reservations.py
├── ui_maintenance.py
│
├── devices.py
├── users.py
├── reservations.py
├── maintenance_service.py
│
├── database_connector.py
├── serializable.py
├── queries.py
│
├── database.json
├── requirements.txt
├── README.md
│
└── mockup_screenshot.png

### Zentrale Dateien

| Datei | Aufgabe |
|---|---|
| `main.py` | Einstiegspunkt und Navigation |
| `main_session_state.py` | Initialisierung des Session States und Services |
| `ui_dashboard.py` | Dashboard-Übersicht |
| `ui_device.py` | Geräteoberfläche |
| `ui_user.py` | Nutzeroberfläche |
| `ui_reservations.py` | Reservierungsoberfläche |
| `ui_maintenance.py` | Wartungsoberfläche |
| `devices.py` | Geräteklasse und Geschäftslogik |
| `users.py` | Nutzerklasse und Geschäftslogik |
| `reservations.py` | Reservierungslogik und Warteliste |
| `maintenance_service.py` | Wartungsplanung und Kostenberechnung |
| `database_connector.py` | Zentraler Datenbankzugriff |
| `serializable.py` | Gemeinsame Persistenzlogik |

---

## Voraussetzungen

Für die Installation und Ausführung werden benötigt:

- Python **3.10 oder höher**
- pip (Python Package Installer)
- Git (zum Klonen des Repositorys)
- Internetverbindung für die Installation der Abhängigkeiten

---

## Installation und Setup

### 1. Repository klonen

git clone https://github.com/Hrubsch/AuD_Case_Study_I.git
cd AuD_Case_Study_I

### 2. Virtuelle Umgebung erstellen

python -m venv .venv

### 3. Virtuelle Umgebung aktivieren

Windows (PowerShell):
.venv\Scripts\Activate.ps1

macOS / Linux:
source .venv/bin/activate

### 4. Abhängigkeiten installieren

python -m pip install --upgrade pip
pip install -r requirements.txt

### 5. Anwendung starten

python -m streamlit run main.py

Falls die Seite nicht im Browser geöffnet wird, kann diese auch über die lokale Adresse angezeigt werden:
http://localhost:8501

---

## Anwendung beenden

Die Anwendung kann jederzeit über die Tastenkombination `Ctrl + C` im Terminal beendet werden.

---

## Datenbank

Für die lokale Speicherung wird TinyDB verwendet.

Die Daten werden in der Datei `database.json` gespeichert.

Die Datenbank wird über die Klasse `DatabaseConnector` zentral verwaltet.

### Eigenschaften

- Lokale Speicherung im JSON-Format
- Keine separate Datenbankinstallation erforderlich
- Persistente Speicherung zwischen Programmstarts
- Getrennte Tabellen für unterschiedliche Datenobjekte

Die Datenbankdatei wird automatisch erstellt, falls sie noch nicht existiert.

**Hinweis:** Bereits vorhandene Daten bleiben auch nach dem Beenden der Anwendung erhalten.

---

## Lizenz und Projektkontext

Dieses Projekt wurde im Rahmen der Lehrveranstaltung Algorithmen und Datenstrukturen (AuD) erstellt.

Es handelt sich um eine Studienarbeit zur Entwicklung einer webbasierten Geräteverwaltung mit Python.
