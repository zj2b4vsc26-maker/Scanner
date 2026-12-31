"""OCR-Prozessor: Texterkennung mit Tesseract"""
import subprocess
from pathlib import Path
from typing import Optional

import pytesseract
from pdf2image import convert_from_path
from PIL import Image


class OCRProcessor:
    """Verarbeitet Dokumente mit OCR (Tesseract)"""

    def __init__(self, languages: str = 'deu+eng'):
        """
        Initialisiert den OCR-Prozessor.

        Args:
            languages: OCR-Sprachen (z.B. 'deu+eng' für Deutsch und Englisch)
        """
        self.languages = languages

    def process_pdf(self, pdf_path: Path) -> str:
        """
        Konvertiert PDF zu Bildern und führt OCR durch.

        Args:
            pdf_path: Pfad zur PDF-Datei

        Returns:
            Extrahierter Text
        """
        try:
            # PDF zu Bildern konvertieren
            images = convert_from_path(str(pdf_path))

            full_text = []
            for image in images:
                text = pytesseract.image_to_string(image, lang=self.languages)
                full_text.append(text)

            return "\n".join(full_text)
        except Exception as e:
            raise RuntimeError(f"Fehler bei OCR-Verarbeitung von {pdf_path}: {e}")

    def process_image(self, image_path: Path) -> str:
        """
        Führt OCR auf einem Bild durch.

        Args:
            image_path: Pfad zur Bilddatei

        Returns:
            Extrahierter Text
        """
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang=self.languages)
            return text
        except Exception as e:
            raise RuntimeError(f"Fehler bei OCR-Verarbeitung von {image_path}: {e}")

    def process_document(self, file_path: Path) -> str:
        """
        Verarbeitet ein Dokument basierend auf seinem Typ.

        Args:
            file_path: Pfad zur Datei

        Returns:
            Extrahierter Text
        """
        suffix = file_path.suffix.lower()

        if suffix == '.pdf':
            return self.process_pdf(file_path)
        elif suffix in {'.png', '.jpg', '.jpeg', '.tiff', '.bmp'}:
            return self.process_image(file_path)
        else:
            raise ValueError(f"Nicht unterstützter Dateityp: {suffix}")
