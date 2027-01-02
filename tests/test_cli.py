"""Tests für die strukturierte Full-info-Ausgabe"""
import json
from pathlib import Path

from click.testing import CliRunner

from src.cli import cli
from src.database import DocumentDatabase


def test_full_info_contains_all_documents_and_fields(tmp_path):
    db_path = tmp_path / 'documents.db'
    database = DocumentDatabase(str(db_path))
    database.add_document(
        file_path=Path('/test/rechnung.pdf'),
        volltext='Rechnung von Musterfirma GmbH',
        dokument_datum='2024-03-15',
        firma='Musterfirma GmbH',
        schlagwoerter=['Rechnung', 'Musterfirma'],
    )
    database.add_document(
        file_path=Path('/test/vertrag.pdf'),
        volltext='Vertrag mit Beispiel AG',
        firma='Beispiel AG',
        schlagwoerter=['Vertrag'],
    )

    result = CliRunner().invoke(cli, ['--db', str(db_path), 'full-info'])

    assert result.exit_code == 0
    documents = json.loads(result.output)
    assert len(documents) == 2
    first = next(document for document in documents if document['datei_name'] == 'rechnung.pdf')
    assert first['datei_pfad'] == '/test/rechnung.pdf'
    assert first['dokument_datum'] == '2024-03-15'
    assert first['firma'] == 'Musterfirma GmbH'
    assert first['volltext'] == 'Rechnung von Musterfirma GmbH'
    assert first['schlagwoerter'] == ['Rechnung', 'Musterfirma']
    assert {'id', 'upload_datum', 'verarbeitet_datum'} <= first.keys()


def test_full_info_returns_empty_json_array_without_documents(tmp_path):
    db_path = tmp_path / 'empty.db'

    result = CliRunner().invoke(cli, ['--db', str(db_path), 'full-info'])

    assert result.exit_code == 0
    assert json.loads(result.output) == []
