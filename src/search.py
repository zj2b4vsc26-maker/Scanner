"""Such-Modul: Erweiterte Such- und Filterfunktionalität"""
import re
from datetime import datetime
from typing import List, Dict, Any, Optional


class DocumentSearch:
    """Erweiterte Suche und Filter für Dokumente"""

    def __init__(self, database):
        """
        Initialisiert die Suche mit Datenbank-Referenz.

        Args:
            database: DocumentDatabase Instanz
        """
        self.db = database

    def search(self, query: str) -> List[Dict[str, Any]]:
        """
        Volltextsuche über alle Dokumente.

        Args:
            query: Suchbegriff

        Returns:
            Liste von passenden Dokumenten
        """
        return self.db.search_documents(query)

    def filter_by_date_range(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Filtert Dokumente nach Datumsbereich.

        Args:
            start_date: Startdatum (YYYY-MM-DD)
            end_date: Enddatum (YYYY-MM-DD)

        Returns:
            Liste von Dokumenten im Datumsbereich
        """
        all_docs = self.db.get_all_documents()
        filtered = [
            doc for doc in all_docs
            if doc['dokument_datum'] and start_date <= doc['dokument_datum'] <= end_date
        ]
        return filtered

    def filter_by_firma(self, firma: str) -> List[Dict[str, Any]]:
        """Filtert Dokumente nach Firma"""
        return self.db.filter_by_firma(firma)

    def extract_date_from_text(self, text: str) -> Optional[str]:
        """
        Extrahiert Datum aus Text mit verschiedenen Formaten.

        Args:
            text: Text aus dem sich das Datum extrahiert werden soll

        Returns:
            Datum im Format YYYY-MM-DD oder None
        """
        # Verschiedene Datumsformate erkennen
        date_patterns = [
            r'\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b',  # DD.MM.YYYY oder DD/MM/YYYY
            r'\b(\d{4})-(\d{2})-(\d{2})\b',  # YYYY-MM-DD
            r'\b(\d{1,2})\.\s+(Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\s+(\d{4})\b',  # DD. Month YYYY
        ]

        month_map = {
            'Januar': '01', 'Februar': '02', 'März': '03', 'April': '04',
            'Mai': '05', 'Juni': '06', 'Juli': '07', 'August': '08',
            'September': '09', 'Oktober': '10', 'November': '11', 'Dezember': '12'
        }

        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if 'T' in pattern or '-' in pattern and len(match.groups()) == 3:
                    # YYYY-MM-DD Format
                    if len(match.group(1)) == 4:
                        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
                    else:
                        # DD.MM.YYYY Format
                        day, month, year = match.groups()
                        return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
                elif len(match.groups()) == 3 and match.group(2) in month_map:
                    # DD. Month YYYY Format
                    day, month_name, year = match.groups()
                    month = month_map[month_name]
                    return f"{year}-{month}-{day.zfill(2)}"

        return None

    def extract_firma_from_text(self, text: str) -> Optional[str]:
        """
        Extrahiert Firmennamen aus Text (heuristisch).

        Args:
            text: Text aus dem die Firma extrahiert werden soll

        Returns:
            Firmenname oder None
        """
        # heuristische Muster für Firmennamen
        firma_patterns = [
            r'\b([A-Z][a-zäöü]+\s+(?:GmbH|AG|KG|GbR|UG|e\.V\.|Inc|Ltd|LLC))\b',
            r'\b(Firma|Unternehmen| Unternehmen:)\s+([A-Z][a-zäöü]+(?:\s+[A-Z][a-zäöü]+)*)\b',
        ]

        for pattern in firma_patterns:
            match = re.search(pattern, text)
            if match:
                if len(match.groups()) > 1:
                    return match.group(2).strip()
                return match.group(1).strip()

        return None

    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """
        Extrahiert Schlüsselwörter aus Text (einfache Implementierung).

        Args:
            text: Text aus dem Schlüsselwörter extrahiert werden sollen
            max_keywords: Maximale Anzahl von Schlüsselwörtern

        Returns:
            Liste von Schlüsselwörtern
        """
        # Einfache Stopwords (könnte erweitert werden)
        stopwords = {
            'der', 'die', 'das', 'und', 'oder', 'aber', 'den', 'dem', 'des',
            'ein', 'eine', 'einer', 'einem', 'einen', 'zu', 'von', 'mit',
            'für', 'auf', 'bei', 'nach', 'über', 'unter', 'im', 'am', 'an',
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'
        }

        # Wörter extrahieren (min. 4 Zeichen, keine Stopwords)
        words = re.findall(r'\b\w{4,}\b', text.lower())
        words = [w for w in words if w not in stopwords]

        # Häufigkeit zählen
        word_count = {}
        for word in words:
            word_count[word] = word_count.get(word, 0) + 1

        # Nach Häufigkeit sortieren
        sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)

        return [word for word, _ in sorted_words[:max_keywords]]
