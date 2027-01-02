"""Datenbank-Modul: SQLite-Operationen für Dokumentenverwaltung"""
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any


class DocumentDatabase:
    """Verwaltet die SQLite-Datenbank für Dokumente"""

    def __init__(self, db_path: str = "documents.db"):
        """
        Initialisiert die Datenbank.

        Args:
            db_path: Pfad zur SQLite-Datenbankdatei
        """
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Erstellt die Datenbank-Tabellen wenn nicht vorhanden"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                datei_pfad TEXT UNIQUE NOT NULL,
                datei_name TEXT NOT NULL,
                upload_datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                dokument_datum DATE,
                firma TEXT,
                volltext TEXT,
                schlagwoerter TEXT,
                verarbeitet_datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def add_document(self, file_path: Path, volltext: str,
                     dokument_datum: Optional[str] = None,
                     firma: Optional[str] = None,
                     schlagwoerter: Optional[List[str]] = None) -> int:
        """
        Fügt ein Dokument zur Datenbank hinzu.

        Args:
            file_path: Pfad zur Datei
            volltext: OCR-extrahierter Text
            dokument_datum: Datum des Dokuments (YYYY-MM-DD)
            firma: Erkannte Firma
            schlagwoerter: Liste von Schlagwörtern

        Returns:
            ID des hinzugefügten Dokuments
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        schlagwoerter_json = json.dumps(schlagwoerter) if schlagwoerter else None

        cursor.execute("""
            INSERT OR REPLACE INTO documents
            (datei_pfad, datei_name, dokument_datum, firma, volltext, schlagwoerter)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(file_path),
            file_path.name,
            dokument_datum,
            firma,
            volltext,
            schlagwoerter_json
        ))

        doc_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return doc_id

    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Holt alle Dokumente aus der Datenbank"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM documents ORDER BY upload_datum DESC")
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_existing_file_paths(self) -> set:
        """Gibt alle bereits verarbeiteten Datei-Pfade zurück"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT datei_pfad FROM documents")
        rows = cursor.fetchall()
        conn.close()

        return {row[0] for row in rows}

    def document_exists(self, file_path: Path) -> bool:
        """Prüft ob ein Dokument bereits in der Datenbank ist"""
        return str(file_path) in self.get_existing_file_paths()

    def search_documents(self, query: str) -> List[Dict[str, Any]]:
        """
        Durchsucht Dokumente nach Stichworten im Volltext.

        Args:
            query: Suchbegriff

        Returns:
            Liste von Dokumenten, die den Suchbegriff enthalten
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM documents
            WHERE volltext LIKE ?
            ORDER BY upload_datum DESC
        """, (f"%{query}%",))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def filter_by_date(self, date: str) -> List[Dict[str, Any]]:
        """Filtert Dokumente nach Datum"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM documents
            WHERE dokument_datum = ?
            ORDER BY upload_datum DESC
        """, (date,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def filter_by_firma(self, firma: str) -> List[Dict[str, Any]]:
        """Filtert Dokumente nach Firma"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM documents
            WHERE firma LIKE ?
            ORDER BY upload_datum DESC
        """, (f"%{firma}%",))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_statistics(self) -> Dict[str, Any]:
        """Holt Statistiken über die Datenbank"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM documents")
        total_docs = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(DISTINCT firma) FROM documents WHERE firma IS NOT NULL")
        unique_firms = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM documents WHERE dokument_datum IS NOT NULL")
        docs_with_date = cursor.fetchone()[0]

        conn.close()

        return {
            'total_documents': total_docs,
            'unique_firms': unique_firms,
            'documents_with_date': docs_with_date,
        }
