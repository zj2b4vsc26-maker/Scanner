# OCR Scanner

Python-Programm zur Verarbeitung und Verwaltung von gescannten Dokumenten (PDFs) mit OCR (Optical Character Recognition).

## Features

- 📁 **Mehrere Ordner einlesen** — Rekursives Scannen von Dokumenten
- 🔍 **OCR-Verarbeitung** — Texterkennung in Deutsch und Englisch (Tesseract)
- 💾 **SQLite-Datenbank** — Speicherung von Metadaten und Volltext
- 🔎 **Durchsuchbar** — Nach Datum, Firma und Schlagwörtern filtern
- 💻 **CLI-Interface** — Einfach zu bedienende Kommandozeilen-Oberfläche

## Voraussetzungen

- Python 3.8+
- Tesseract OCR (mit Deutsch- und Englisch-Sprachdaten)
- Poppler (für PDF-zu-Bild-Konvertierung)

### Installation unter Ubuntu/Debian

```bash
sudo apt-get install tesseract-ocr tesseract-ocr-deu tesseract-ocr-eng poppler-utils
```

### Installation unter macOS

```bash
brew install tesseract tesseract-lang poppler
```

### Python-Abhängigkeiten

```bash
pip install -r requirements.txt
```

## Verwendung

### In VS Code (empfohlen)

Öffne das Repository in VS Code und drücke `F5` zum Debuggen. siehe [VS_CODE.md](VS_CODE.md) für Details.

Verfügbare Debug-Konfigurationen:
- Scan Directory
- Search
- List All
- Full Info — Alle Dokumentinformationen einschließlich Schlagwörter als JSON
- Stats
- Filter (Date/Firma)

### CLI

Alternativ kannst du die CLI direkt verwenden:

### Dokumente scannen und verarbeiten

```bash
python main.py scan /pfad/zu/ordner
```

### Nach Stichworten suchen

```bash
python main.py search "Rechnung Musterfirma"
```

### Nach Datum filtern

```bash
python main.py filter --date 2024-03-15
```

### Nach Firma filtern

```bash
python main.py filter --firma "Musterfirma GmbH"
```

### Alle Dokumente anzeigen

```bash
python main.py list
```

### Vollständige Informationen aller Dokumente

```bash
python main.py full-info
```

Die Ausgabe ist ein JSON-Array. Jedes Dokument enthält alle gespeicherten Felder; `schlagwoerter` wird als Liste ausgegeben.

### Statistiken anzeigen

```bash
python main.py stats
```

## Tests

Tests werden mit pytest ausgeführt.

### Installation der Test-Abhängigkeiten

```bash
pip install -r requirements-test.txt
```

### Tests ausführen

```bash
# Alle Tests
pytest

# Mit Coverage Report
pytest --cov=src --cov-report=html

# Spezifische Test-Datei
pytest tests/test_scanner.py

# Spezifischer Test
pytest tests/test_scanner.py::TestScanDirectory::test_scan_finds_pdf_files
```

### Tests in VS Code

Die Tests können auch direkt in VS Code ausgeführt werden:
1. Öffne die Test-Ansicht (Flask-Symbol in der Activity Bar)
2. Klicke auf "Run All Tests" oder einzelne Tests

## Projektstruktur

```
scanner/
├── src/
│   ├── scanner.py          # Ordner scannen und Dateien finden
│   ├── ocr_processor.py    # OCR-Verarbeitung (Tesseract)
│   ├── database.py         # SQLite-Datenbank-Operationen
│   ├── search.py           # Such- und Filterlogik
│   └── cli.py              # Command-line Interface
├── tests/                  # Unit-Tests
├── main.py                 # Entry Point
├── requirements.txt        # Python-Abhängigkeiten
└── README.md               # Diese Datei
```

## Datenmodell

Die SQLite-Datenbank speichert folgende Informationen pro Dokument:

| Feld | Beschreibung |
|------|--------------|
| `id` | Eindeutige ID |
| `datei_pfad` | Vollständiger Pfad zur Datei |
| `datei_name` | Dateiname |
| `upload_datum` | Zeit점 der Verarbeitung |
| `dokument_datum` | Extrahiertes Dokumentdatum |
| `firma` | Erkannte Firma/Absender |
| `volltext` | OCR-Extrahierter Text |
| `schlagwoerter` | Extrahierte Schlüsselwörter |

## Lizenz

MIT
