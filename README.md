# Case Study I – Geräte-Verwaltung an einer Hochschule

Webanwendung zur Verwaltung von Hochschulgeräten (z. B. 3D-Drucker, Laser-Cutter,...) und verantwortlichen Nutzern durch einen Administrator.

**Teammitglieder:**
* Louis Hentschel
* Julian Hrubesch

## UI Mockup

![Screenshot des UI-Mockups](mockup_screenshot.png)

## Projektstruktur & Architektur

Das Projekt folgt einer 3-Schichten-Architektur:
1. **User-Interface (`streamlit`):** Weboberfläche zur Eingabe und Anzeige der Daten (`mockup_ui.py`, `main.py`)
2. **Business Logic:** Klassen `User` und `Device` zur Datenverarbeitung
3. **Datenbankzugriff (`DatabaseConnector`):** Zentraler Zugriff auf die TinyDB-Datenbank für die lokale Speicherung der Nutzer- und Gerätedaten



## Installation und Setup (Windows PowerShell)

1. **Repository klonen:**
   ```powershell
   git clone [https://github.com/Hrubsch/Algorithmen_und_Datenstrukturen_Projekt_I.git](https://github.com/Hrubsch/Algorithmen_und_Datenstrukturen_Projekt_I.git)
   cd Algorithmen_und_Datenstrukturen_Projekt_I