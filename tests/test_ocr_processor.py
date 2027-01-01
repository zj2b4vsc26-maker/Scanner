"""Tests für ocr_processor-Modul"""
import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from src.ocr_processor import OCRProcessor


class TestOCRProcessor:
    """Tests für OCRProcessor Klasse"""

    def test_init_default_languages(self):
        """Testet Initialisierung mit Standard-Sprachen"""
        ocr = OCRProcessor()
        assert ocr.languages == 'deu+eng'

    def test_init_custom_languages(self):
        """Testet Initialisierung mit benutzerdefinierten Sprachen"""
        ocr = OCRProcessor(languages='deu')
        assert ocr.languages == 'deu'

    @patch('src.ocr_processor.pytesseract.image_to_string')
    @patch('src.ocr_processor.Image.open')
    def test_process_image(self, mock_image_open, mock_ocr):
        """Testet OCR-Verarbeitung eines Bildes"""
        # Mock das Bild
        mock_image = MagicMock()
        mock_image_open.return_value = mock_image
        mock_ocr.return_value = "Extrahierter Text"

        ocr = OCRProcessor()
        result = ocr.process_image(Path("/test/image.png"))

        assert result == "Extrahierter Text"
        mock_image_open.assert_called_once()
        mock_ocr.assert_called_once()

    @patch('src.ocr_processor.pytesseract.image_to_string')
    @patch('src.ocr_processor.Image.open')
    def test_process_image_error(self, mock_image_open, mock_ocr):
        """Testet Fehlerbehandlung bei Bild-Verarbeitung"""
        mock_image_open.side_effect = Exception("Bild kann nicht geöffnet werden")

        ocr = OCRProcessor()
        with pytest.raises(RuntimeError, match="Fehler bei OCR-Verarbeitung"):
            ocr.process_image(Path("/test/image.png"))

    @patch('src.ocr_processor.convert_from_path')
    @patch('src.ocr_processor.pytesseract.image_to_string')
    def test_process_pdf(self, mock_ocr, mock_convert):
        """Testet OCR-Verarbeitung einer PDF"""
        # Mock PDF zu Bilder Konvertierung
        mock_image1 = MagicMock()
        mock_image2 = MagicMock()
        mock_convert.return_value = [mock_image1, mock_image2]
        mock_ocr.side_effect = ["Text von Seite 1", "Text von Seite 2"]

        ocr = OCRProcessor()
        result = ocr.process_pdf(Path("/test/document.pdf"))

        assert "Text von Seite 1" in result
        assert "Text von Seite 2" in result
        assert mock_convert.called
        assert mock_ocr.call_count == 2

    @patch('src.ocr_processor.convert_from_path')
    def test_process_pdf_error(self, mock_convert):
        """Testet Fehlerbehandlung bei PDF-Verarbeitung"""
        mock_convert.side_effect = Exception("PDF kann nicht konvertiert werden")

        ocr = OCRProcessor()
        with pytest.raises(RuntimeError, match="Fehler bei OCR-Verarbeitung"):
            ocr.process_pdf(Path("/test/document.pdf"))

    @patch('src.ocr_processor.OCRProcessor.process_pdf')
    def test_process_document_pdf(self, mock_process_pdf):
        """Testet process_document mit PDF"""
        mock_process_pdf.return_value = "PDF Text"

        ocr = OCRProcessor()
        result = ocr.process_document(Path("/test/document.pdf"))

        assert result == "PDF Text"
        mock_process_pdf.assert_called_once()

    @patch('src.ocr_processor.OCRProcessor.process_image')
    def test_process_document_image(self, mock_process_image):
        """Testet process_document mit Bild"""
        mock_process_image.return_value = "Bild Text"

        ocr = OCRProcessor()
        result = ocr.process_document(Path("/test/image.png"))

        assert result == "Bild Text"
        mock_process_image.assert_called_once()

    def test_process_document_unsupported(self):
        """Testet process_document mit nicht unterstütztem Dateityp"""
        ocr = OCRProcessor()
        with pytest.raises(ValueError, match="Nicht unterstützter Dateityp"):
            ocr.process_document(Path("/test/document.txt"))
