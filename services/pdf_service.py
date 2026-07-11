"""
services/pdf_service.py – PDF Upload & Text Extraction Service
==============================================================
Accepts a file-like object from Flask's request.files, validates it,
extracts readable text with PyMuPDF (fitz), and returns a clean string.

Deliberately mirrors the return convention of youtube_service.py:

    extract_text(file, filename) -> tuple[str, str | None]
        On success:  (text, None)
        On failure:  ("",   "human-readable error message")

The extracted text is source-agnostic plain text that can be passed
directly to granite_service.generate_summary() or
granite_service.answer_question() without any modification to the AI layer.

No AI logic lives here — this service only handles file I/O.
"""

import io
import re
import logging
from typing import Optional, BinaryIO

import fitz  # PyMuPDF

# ---------------------------------------------------------------------------
# Module-level logger
# ---------------------------------------------------------------------------
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024   # 10 MB hard limit
ALLOWED_MIME_HEADER = b"%PDF"             # PDF magic bytes (first 4)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _is_pdf_bytes(data: bytes) -> bool:
    """Return True if the raw bytes begin with the PDF magic header (%PDF)."""
    return data[:4] == ALLOWED_MIME_HEADER


def _clean_text(raw: str) -> str:
    """
    Normalise extracted PDF text:
      - Collapse runs of whitespace / line-breaks into single spaces
      - Strip leading/trailing whitespace
    """
    # Replace various whitespace sequences with a single space
    text = re.sub(r"[ \t]+", " ", raw)          # horizontal whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)       # more than 2 newlines → 2
    text = re.sub(r" *\n *", "\n", text)         # spaces around newlines
    return text.strip()


def _extract_with_fitz(data: bytes) -> tuple[str, int, bool]:
    """
    Open a PDF from bytes and extract all readable text.

    Returns:
        (text, page_count, is_encrypted)
        - text:         full extracted text (may be empty for image-only PDFs)
        - page_count:   total number of pages
        - is_encrypted: True if the document is password-protected
    """
    doc = fitz.open(stream=data, filetype="pdf")
    page_count  = doc.page_count
    is_encrypted = doc.is_encrypted

    if is_encrypted:
        doc.close()
        return "", page_count, True

    parts = []
    for page in doc:
        parts.append(page.get_text())

    doc.close()
    return "\n".join(parts), page_count, False


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_text(
    file: BinaryIO,
    filename: str,
) -> tuple[str, Optional[str], dict]:
    """
    Validate and extract readable text from an uploaded PDF file.

    Args:
        file:     File-like object from Flask's request.files (e.g. request.files['pdf']).
        filename: Original filename string from the upload (used for extension check).

    Returns:
        A 3-tuple of (text, error_message, metadata):
          - On success: (non-empty text, None, {filename, page_count, char_count})
          - On failure: ("", error string, {})
    """
    # ── 1. Filename / extension check ─────────────────────────────────
    if not filename or not filename.strip():
        return "", "No filename was provided with the upload.", {}

    if not filename.lower().endswith(".pdf"):
        return "", "Only PDF files are accepted. Please upload a .pdf file.", {}

    # ── 2. Read raw bytes ──────────────────────────────────────────────
    try:
        data = file.read()
    except Exception as exc:
        logger.error("Failed to read uploaded file: %s", exc, exc_info=True)
        return "", "Could not read the uploaded file. Please try again.", {}

    # ── 3. Size guard ──────────────────────────────────────────────────
    if len(data) == 0:
        return "", "The uploaded file is empty.", {}

    if len(data) > MAX_FILE_SIZE_BYTES:
        mb = len(data) / (1024 * 1024)
        return "", (
            f"File is too large ({mb:.1f} MB). "
            "Maximum allowed size is 10 MB."
        ), {}

    # ── 4. Magic-byte validation ───────────────────────────────────────
    if not _is_pdf_bytes(data):
        return "", (
            "The uploaded file does not appear to be a valid PDF. "
            "Please check the file and try again."
        ), {}

    # ── 5. Extract text with PyMuPDF ──────────────────────────────────
    try:
        raw_text, page_count, is_encrypted = _extract_with_fitz(data)
    except Exception as exc:
        logger.error("PyMuPDF extraction error: %s", exc, exc_info=True)
        return "", (
            "An error occurred while reading the PDF. "
            "The file may be corrupted. Please try a different file."
        ), {}

    # ── 6. Encryption guard ────────────────────────────────────────────
    if is_encrypted:
        return "", (
            "This PDF is password-protected and cannot be read. "
            "Please upload an unencrypted file."
        ), {}

    # ── 7. Readable text guard ─────────────────────────────────────────
    clean = _clean_text(raw_text)

    if not clean:
        return "", (
            "No readable text was found in this PDF. "
            "It may be a scanned image document. "
            "Please upload a PDF with selectable text."
        ), {}

    # ── 8. Build metadata ──────────────────────────────────────────────
    metadata = {
        "filename":   filename,
        "page_count": page_count,
        "char_count": len(clean),
    }

    logger.info(
        "PDF extracted: '%s', %d pages, %d characters.",
        filename,
        page_count,
        len(clean),
    )

    return clean, None, metadata
