"""Tests für database-Modul"""
import pytest
import tempfile
import os
from pathlib import Path

from src.database import DocumentDatabase


@pytest.fixture
def temp_db():
    """Fixture für temporäre Datenbank"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    db = DocumentDatabase(db_path)
    yield db
    # Cleanup
    os.unlink(db_path)


@pytest.fixture
def sample_file_path():
    """Fixture für einen Beispiel-Dateipfad"""
    return Path("/test/document.pdf")


class TestDocumentDatabase:
    """Tests für DocumentDatabase Klasse"""

    def test_init_creates_table(self, temp_db):
        """Testet dass die Tabelle bei Initialisierung erstellt wird"""
        # Die Tabelle sollte existieren - wir können das durch ein Query testen
        all_docs = temp_db.get_all_documents()
        assert all_docs == []

    def test_add_document_minimal(self, temp_db, sample_file_path):
        """Testet Hinzufügen eines Dokuments mit minimalen Informationen"""
        doc_id = temp_db.add_document(
            file_path=sample_file_path,
            volltext="Test content"
        )
        assert doc_id > 0

        docs = temp_db.get_all_documents()
        assert len(docs) == 1
        assert docs[0]['datei_name'] == "document.pdf"
        assert docs[0]['volltext'] == "Test content"

    def test_add_document_full(self, temp_db, sample_file_path):
        """Testet Hinzufügen eines Dokuments mit allen Informationen"""
        doc_id = temp_db.add_document(
            file_path=sample_file_path,
            volltext="Rechnung von Musterfirma GmbH",
            dokument_datum="2024-03-15",
            firma="Musterfirma GmbH",
            schlagwoerter=["Rechnung", "Musterfirma"]
        )
        assert doc_id > 0

        docs = temp_db.get_all_documents()
        assert len(docs) == 1
        doc = docs[0]
        assert doc['dokument_datum'] == "2024-03-15"
        assert doc['firma'] == "Musterfirma GmbH"
        assert "Rechnung" in doc['schlagwoerter']

    def test_add_document_replace_existing(self, temp_db, sample_file_path):
        """Testet dass existierende Dokumente ersetzt werden (UNIQUE constraint)"""
        temp_db.add_document(
            file_path=sample_file_path,
            volltext="Erster Text"
        )
        temp_db.add_document(
            file_path=sample_file_path,
            volltext="Zweiter Text"
        )

        docs = temp_db.get_all_documents()
        assert len(docs) == 1
        assert docs[0]['volltext'] == "Zweiter Text"

    def test_search_documents(self, temp_db):
        """Testet Volltextsuche"""
        temp_db.add_document(
            file_path=Path("/test/doc1.pdf"),
            volltext="Rechnung von Musterfirma"
        )
        temp_db.add_document(
            file_path=Path("/test/doc2.pdf"),
            volltext="Angebot von anderer Firma"
        )

        results = temp_db.search_documents("Rechnung")
        assert len(results) == 1
        assert results[0]['datei_name'] == "doc1.pdf"

    def test_search_documents_no_results(self, temp_db):
        """Testet Suche ohne Ergebnisse"""
        temp_db.add_document(
            file_path=Path("/test/doc1.pdf"),
            volltext="Rechnung"
        )

        results = temp_db.search_documents("NichtVorhanden")
        assert len(results) == 0

    def test_filter_by_date(self, temp_db):
        """Testet Filter nach Datum"""
        temp_db.add_document(
            file_path=Path("/test/doc1.pdf"),
            volltext="Test",
            dokument_datum="2024-03-15"
        )
        temp_db.add_document(
            file_path=Path("/test/doc2.pdf"),
            volltext="Test",
            dokument_datum="2024-04-20"
        )

        results = temp_db.filter_by_date("2024-03-15")
        assert len(results) == 1
        assert results[0]['datei_name'] == "doc1.pdf"

    def test_filter_by_firma(self, temp_db):
        """Testet Filter nach Firma"""
        temp_db.add_document(
            file_path=Path("/test/doc1.pdf"),
            volltext="Test",
            firma="Musterfirma GmbH"
        )
        temp_db.add_document(
            file_path=Path("/test/doc2.pdf"),
            volltext="Test",
            firma="Andere Firma AG"
        )

        results = temp_db.filter_by_firma("Musterfirma")
        assert len(results) == 1
        assert results[0]['firma'] == "Musterfirma GmbH"

    def test_get_statistics_empty(self, temp_db):
        """Testet Statistiken einer leeren Datenbank"""
        stats = temp_db.get_statistics()
        assert stats['total_documents'] == 0
        assert stats['unique_firms'] == 0
        assert stats['documents_with_date'] == 0

    def test_get_statistics_with_data(self, temp_db):
        """Testet Statistiken mit Daten"""
        temp_db.add_document(
            file_path=Path("/test/doc1.pdf"),
            volltext="Test",
            dokument_datum="2024-03-15",
            firma="Firma A"
        )
        temp_db.add_document(
            file_path=Path("/test/doc2.pdf"),
            volltext="Test",
            dokument_datum="2024-04-20",
            firma="Firma B"
        )
        temp_db.add_document(
            file_path=Path("/test/doc3.pdf"),
            volltext="Test",
            firma="Firma A"  # Gleiche Firma
        )

        stats = temp_db.get_statistics()
        assert stats['total_documents'] == 3
        assert stats['unique_firms'] == 2  # Firma A und Firma B
        assert stats['documents_with_date'] == 2

    def test_get_existing_file_paths_empty(self, temp_db):
        """Testet get_existing_file_paths einer leeren Datenbank"""
        paths = temp_db.get_existing_file_paths()
        assert paths == set()

    def test_get_existing_file_paths_with_data(self, temp_db):
        """Testet get_existing_file_paths mit Daten"""
        temp_db.add_document(
            file_path=Path("/test/doc1.pdf"),
            volltext="Test"
        )
        temp_db.add_document(
            file_path=Path("/test/doc2.pdf"),
            volltext="Test"
        )

        paths = temp_db.get_existing_file_paths()
        assert len(paths) == 2
        assert "/test/doc1.pdf" in paths
        assert "/test/doc2.pdf" in paths

    def test_document_exists(self, temp_db):
        """Testet document_exists Methode"""
        test_path = Path("/test/doc1.pdf")

        # Noch nicht vorhanden
        assert not temp_db.document_exists(test_path)

        # Hinzufügen
        temp_db.add_document(file_path=test_path, volltext="Test")

        # Jetzt vorhanden
        assert temp_db.document_exists(test_path)
