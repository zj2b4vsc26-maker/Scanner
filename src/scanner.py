"""Scanner-Modul: Rekursive Ordner-Suche für Dokumente"""
import os
from pathlib import Path
from typing import List


SUPPORTED_EXTENSIONS = {'.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp'}


def scan_directory(directory: str) -> List[Path]:
    """
    Scannt ein Verzeichnis rekursiv nach unterstützten Dokumenten.

    Args:
        directory: Pfad zum zu scannenden Verzeichnis

    Returns:
        Liste von Path-Objekten für gefundene Dokumente
    """
    directory_path = Path(directory)
    if not directory_path.exists():
        raise ValueError(f"Verzeichnis nicht gefunden: {directory}")

    documents = []
    for root, _, files in os.walk(directory_path):
        for file in files:
            file_path = Path(root) / file
            if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
                documents.append(file_path)

    return documents


def get_file_info(file_path: Path) -> dict:
    """
    Extrahiert Metadaten aus einer Datei.

    Args:
        file_path: Pfad zur Datei

    Returns:
        Dictionary mit Metadaten
    """
    stat = file_path.stat()
    return {
        'name': file_path.name,
        'path': str(file_path),
        'extension': file_path.suffix.lower(),
        'size_bytes': stat.st_size,
        'modified': stat.st_mtime,
    }
