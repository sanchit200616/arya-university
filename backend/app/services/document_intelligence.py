"""Defensive document intake helpers.

Malware scanning and text extraction do not establish
identity or document authenticity.
"""

from __future__ import annotations

import logging
import shutil
# Required for local ClamAV integration.
import subprocess  # nosec B404
import zipfile
from pathlib import Path

logger = logging.getLogger("arya_university.documents")

MAX_EXTRACTED_TEXT = 12_000
MAX_PDF_PAGES = 50
MAX_IMAGE_PIXELS = 20_000_000
MAX_DOCX_ENTRIES = 2_000
MAX_DOCX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
MAX_DOCX_ENTRY_BYTES = 20 * 1024 * 1024
MAX_DOCX_COMPRESSION_RATIO = 200
OCR_TIMEOUT_SECONDS = 15
SCAN_TIMEOUT_SECONDS = 20

SIGNATURES = {
    ".pdf": lambda b: b.startswith(b"%PDF-"),
    ".png": lambda b: b.startswith(b"\x89PNG\r\n\x1a\n"),
    ".jpg": lambda b: b.startswith(b"\xff\xd8\xff"),
    ".jpeg": lambda b: b.startswith(b"\xff\xd8\xff"),
    ".docx": lambda b: b.startswith(b"PK\x03\x04"),
    ".doc": lambda b: b.startswith(
        bytes.fromhex("D0CF11E0A1B11AE1")
    ),
    ".txt": lambda b: b"\x00" not in b[:4096],
}


def validate_document(
    filename: str,
    content: bytes,
) -> tuple[bool, str]:

    if not content:
        return False, "Uploaded file is empty"

    ext = Path(filename).suffix.lower()

    if ext not in SIGNATURES:
        return False, "Unsupported extension"

    if not SIGNATURES[ext](content):
        return False, "File signature does not match the extension"

    return True, "Signature accepted; authenticity is not verified"


def scan_with_clamav(path: str) -> dict:

    binary = shutil.which("clamdscan") or shutil.which("clamscan")

    if not binary:
        return {
            "available": False,
            "status": "NOT_SCANNED",
            "detail": "ClamAV is not installed",
        }

    try:
        executable = Path(binary).resolve(strict=True)
        document_path = Path(path).resolve(strict=True)

        if not executable.is_file() or not document_path.is_file():
            return {
                "available": True,
                "status": "ERROR",
                "detail": "Invalid scanner or document path",
            }

        # Executable selected from fixed ClamAV names.
        # Absolute paths and argument-list execution prevent
        # shell interpretation of uploaded filenames.
        result = subprocess.run(  # nosec B603
            [
                str(executable),
                "--no-summary",
                str(document_path),
            ],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=SCAN_TIMEOUT_SECONDS,
            shell=False,
        )

        if result.returncode == 0:
            return {
                "available": True,
                "status": "CLEAN",
                "detail": "ClamAV reported no detection",
            }

        if result.returncode == 1:
            return {
                "available": True,
                "status": "INFECTED",
                "detail": "ClamAV detected a threat",
            }

        logger.warning("Document malware scanner returned an error.")

        return {
            "available": True,
            "status": "ERROR",
            "detail": "Malware scanning could not be completed",
        }

    except subprocess.TimeoutExpired:

        logger.warning("Document malware scanning timed out.")

        return {
            "available": True,
            "status": "ERROR",
            "detail": "Malware scanning timed out",
        }

    except Exception:

        logger.warning("Document malware scanning failed.")

        return {
            "available": True,
            "status": "ERROR",
            "detail": "Malware scanning could not be completed",
        }


def _validate_docx_archive(path: str) -> bool:

    with zipfile.ZipFile(path) as archive:

        entries = archive.infolist()

        if len(entries) > MAX_DOCX_ENTRIES:
            return False

        total_size = 0
        names = set()

        for entry in entries:

            name = entry.filename.replace("\\", "/")

            if (
                name.startswith("/")
                or ".." in name.split("/")
                or ":" in name
                or name in names
            ):
                return False

            names.add(name)

            if entry.flag_bits & 0x1:
                return False

            if entry.file_size > MAX_DOCX_ENTRY_BYTES:
                return False

            total_size += entry.file_size

            if total_size > MAX_DOCX_UNCOMPRESSED_BYTES:
                return False

            if entry.file_size > 0:
                ratio = entry.file_size / max(entry.compress_size, 1)

                if ratio > MAX_DOCX_COMPRESSION_RATIO:
                    return False

        return (
            "[Content_Types].xml" in names
            and "word/document.xml" in names
        )


def _extraction_result(text: str, method: str) -> dict:

    return {
        "available": True,
        "text": text[:MAX_EXTRACTED_TEXT],
        "method": method,
    }


def _extraction_unavailable(method: str, detail: str) -> dict:

    return {
        "available": False,
        "text": "",
        "method": method,
        "detail": detail,
    }


def extract_text(path: str, extension: str) -> dict:

    ext = extension.lower()

    try:

        if ext == ".txt":

            with Path(path).open(
                "r",
                encoding="utf-8",
                errors="replace",
            ) as document:

                return _extraction_result(
                    document.read(MAX_EXTRACTED_TEXT),
                    "text",
                )

        if ext == ".pdf":

            try:
                import pymupdf

                parts = []
                remaining = MAX_EXTRACTED_TEXT

                with pymupdf.open(path) as document:

                    if document.needs_pass:
                        return _extraction_unavailable(
                            "restricted",
                            "Encrypted PDF extraction is not supported",
                        )

                    if len(document) > MAX_PDF_PAGES:
                        return _extraction_unavailable(
                            "restricted",
                            "PDF exceeds the extraction page limit",
                        )

                    for page in document:

                        if remaining <= 0:
                            break

                        text = page.get_text()[:remaining]

                        parts.append(text)

                        remaining -= len(text) + 1

                return _extraction_result(
                    "\n".join(parts),
                    "pymupdf",
                )

            except ImportError:

                return _extraction_unavailable(
                    "unavailable",
                    "Install pymupdf for PDF text extraction",
                )

        if ext in {".png", ".jpg", ".jpeg"}:

            try:
                from PIL import Image
                import pytesseract

                with Image.open(path) as image:

                    width, height = image.size

                    if width * height > MAX_IMAGE_PIXELS:

                        return _extraction_unavailable(
                            "restricted",
                            "Image exceeds the extraction pixel limit",
                        )

                    text = pytesseract.image_to_string(
                        image,
                        timeout=OCR_TIMEOUT_SECONDS,
                    )

                return _extraction_result(
                    text,
                    "tesseract",
                )

            except ImportError:

                return _extraction_unavailable(
                    "unavailable",
                    "Install Pillow, pytesseract and Tesseract",
                )

        if ext == ".docx":

            if not _validate_docx_archive(path):

                return _extraction_unavailable(
                    "restricted",
                    "DOCX archive failed safety validation",
                )

            try:
                from docx import Document as DocxDocument

                document = DocxDocument(path)

                parts = []
                remaining = MAX_EXTRACTED_TEXT

                for paragraph in document.paragraphs:

                    if remaining <= 0:
                        break

                    text = paragraph.text[:remaining]

                    parts.append(text)

                    remaining -= len(text) + 1

                return _extraction_result(
                    "\n".join(parts),
                    "python-docx",
                )

            except ImportError:

                return _extraction_unavailable(
                    "unavailable",
                    "Install python-docx for DOCX extraction",
                )

        return {
            "available": False,
            "text": "",
            "method": "unsupported",
        }

    except Exception:

        logger.warning("Document text extraction failed.")

        return _extraction_unavailable(
            "error",
            "Document text extraction could not be completed",
        )