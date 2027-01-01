"""Tests für scanner-Modul"""
import pytest
from pathlib import Path
import tempfile
import os

from src.scanner import scan_directory, get_file_info, SUPPORTED_EXTENSIONS


class TestScanDirectory:
    """Tests für scan_directory Funktion"""

    def test_scan_empty_directory(self):
        """Testet Scan eines leeren Verzeichnisses"""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = scan_directory(tmpdir)
            assert result == []

    def test_scan_nonexistent_directory(self):
        """Testet Scan eines nicht existierenden Verzeichnisses"""
        with pytest.raises(ValueError, match="Verzeichnis nicht gefunden"):
            scan_directory("/nonexistent/path")

    def test_scan_finds_pdf_files(self):
        """Testet dass PDF-Dateien gefunden werden"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Erstelle eine Test-PDF
            pdf_path = Path(tmpdir) / "test.pdf"
            pdf_path.touch()

            result = scan_directory(tmpdir)
            assert len(result) == 1
            assert result[0].name == "test.pdf"

    def test_scan_finds_multiple_extensions(self):
        """Testet dass verschiedene Dateierweiterungen gefunden werden"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Erstelle Dateien mit verschiedenen Erweiterungen
            for ext in ['.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
                (Path(tmpdir) / f"test{ext}").touch()

            # Erstelle auch eine nicht unterstützte Datei
            (Path(tmpdir) / "test.txt").touch()

            result = scan_directory(tmpdir)
            assert len(result) == 6  # Nur unterstützte Erweiterungen

    def test_scan_recursive(self):
        """Testet rekursives Scannen von Unterverzeichnissen"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Erstelle Unterverzeichnis mit Datei
            subdir = Path(tmpdir) / "subdir"
            subdir.mkdir()
            (subdir / "test.pdf").touch()
            (Path(tmpdir) / "root.pdf").touch()

            result = scan_directory(tmpdir)
            assert len(result) == 2

    def test_scan_case_insensitive_extension(self):
        """Testet dass Erweiterungen case-insensitive erkannt werden"""
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "test.PDF").touch()
            (Path(tmpdir) / "test.PnG").touch()

            result = scan_directory(tmpdir)
            assert len(result) == 2


class TestGetFileInfo:
    """Tests für get_file_info Funktion"""

    def test_get_file_info_basic(self):
        """Testet grundlegende Metadaten-Extraktion"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = Path(tmp.name)

        info = get_file_info(tmp_path)

        assert info['name'] == tmp_path.name
        assert info['path'] == str(tmp_path)
        assert info['extension'] == '.pdf'
        assert 'size_bytes' in info
        assert 'modified' in info
        assert info['size_bytes'] >= 0

        # Cleanup
        tmp_path.unlink()

    def test_get_file_info_extension_lowercase(self):
        """Testet dass Extension in Kleinbuchstaben zurückgegeben wird"""
        with tempfile.NamedTemporaryFile(suffix='.PDF', delete=False) as tmp:
            tmp_path = Path(tmp.name)

        info = get_file_info(tmp_path)
        assert info['extension'] == '.pdf'

        tmp_path.unlink()
