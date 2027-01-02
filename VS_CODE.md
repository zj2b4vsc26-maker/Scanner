# OCR Scanner - VS Code

## Öffnen in VS Code

1. Repository klonen:
   ```bash
   git clone https://github.com/zj2b4vsc26-maker/Scanner.git
   cd Scanner
   ```

2. In VS Code öffnen:
   ```bash
   code .
   ```

3. Python-Extension installieren ( falls noch nicht geschehen )

4. Virtual Environment erstellen und Aktivieren:
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS/Linux
   # oder: venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   ```

## Verwendung in VS Code

### Debuggen (F5)

Drücke `F5` oder gehe zu `Run and Debug` (Linke Seitenleiste) und wähle eine der Konfigurationen:

- **Scan Directory** — Ordner mit Dokumenten scannen
- **Search** — Nach Stichworten suchen
- **List All** — Alle Dokumente anzeigen
- **Full Info** — Alle Informationen aller Dokumente einschließlich Schlagwörter als strukturiertes JSON
- **Stats** — Statistiken anzeigen
- **Filter by Date** — Nach Datum filtern
- **Filter by Firma** — Nach Firma filtern

### Tasks (Terminal)

Drücke `Ctrl+Shift+P` (Windows/Linux) oder `Cmd+Shift+P` (macOS) und wähle:
- `Tasks: Run Task`
- Wähle eine der OCR Scanner Tasks

### CLI (weiterhin möglich)

Die CLI funktioniert weiterhin wie bisher:

```bash
# Dokumente scannen
python main.py scan /pfad/zu/ordner

# Suchen
python main.py search "Rechnung"

# Liste
python main.py list

# Vollständige Informationen aller Dokumente
python main.py full-info

# Statistiken
python main.py stats
```

## Projektstruktur

```
Scanner/
├── .vscode/              # VS Code Konfiguration
│   ├── launch.json       # Debug-Konfigurationen
│   ├── tasks.json        # Terminal-Tasks
│   └── settings.json     # Python-Einstellungen
├── src/                  # Quellcode
├── tests/                # Tests
├── main.py               # Entry Point (CLI)
├── requirements.txt
└── README.md
```
