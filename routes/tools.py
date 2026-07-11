"""
routes/tools.py – Study Tools Blueprint
=========================================
Handles all routes for the AI Study Tools feature:

  GET  /tools                – Render the study tools page
  POST /tools/flashcards     – Generate flashcards from session material
  POST /tools/mcqs           – Generate MCQs from session material
  POST /tools/notes          – Generate study notes from session material
  POST /tools/definitions    – Generate definitions table from session material
  GET  /tools/download       – Download generated content as .md or .txt

Context source priority:
  1. YouTube session transcript  (session["yt_transcript"])
  2. PDF temp file               (temp/current_pdf.txt)

Business logic lives entirely in services/tools_service.py.
This file handles only HTTP plumbing.
"""

import logging
import os
from flask import (
    Blueprint,
    render_template,
    request,
    session,
    jsonify,
    Response,
)

from services.tools_service import (
    generate_flashcards,
    generate_mcqs,
    generate_notes,
    generate_definitions,
)

# ---------------------------------------------------------------------------
# Blueprint definition
# ---------------------------------------------------------------------------
tools_bp = Blueprint("tools", __name__, url_prefix="/tools")

logger = logging.getLogger(__name__)

_PDF_TEMP_FILE = os.path.join("temp", "current_pdf.txt")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _json_error(message: str, status: int = 400):
    """Return a consistent JSON error envelope."""
    return jsonify({"success": False, "error": message}), status


def _json_ok(**data):
    """Return a consistent JSON success envelope."""
    return jsonify({"success": True, **data})


def _get_study_text() -> str:
    """
    Return the currently loaded study material from the session.

    Checks YouTube transcript first, then falls back to the PDF temp file.
    Returns an empty string if no material is loaded.
    """
    # YouTube transcript (stored directly in Flask session)
    yt_text = session.get("yt_transcript", "").strip()
    if yt_text:
        return yt_text

    # PDF text (stored in temp file by routes/pdf.py)
    if os.path.exists(_PDF_TEMP_FILE):
        try:
            with open(_PDF_TEMP_FILE, "r", encoding="utf-8") as fh:
                pdf_text = fh.read().strip()
            if pdf_text:
                return pdf_text
        except OSError as exc:
            logger.warning("Could not read PDF temp file: %s", exc)

    return ""


def _get_source_label() -> str:
    """Return a human-readable label for the currently active source."""
    if session.get("yt_transcript", "").strip():
        return "YouTube Transcript"
    if os.path.exists(_PDF_TEMP_FILE):
        meta = session.get("pdf_meta", {})
        name = meta.get("filename", "PDF Document")
        return name
    return ""


def _is_granite_error(text: str) -> bool:
    """Return True if the text represents an IBM API or credential error."""
    return text.startswith("Configuration error:") or text.startswith("IBM Granite")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@tools_bp.route("/", methods=["GET"])
def index():
    """Render the Study Tools page."""
    source_label = _get_source_label()
    has_material = bool(_get_study_text())
    return render_template(
        "tools.html",
        source_label=source_label,
        has_material=has_material,
    )


@tools_bp.route("/flashcards", methods=["POST"])
def flashcards():
    """
    POST /tools/flashcards
    Generate 12 Q&A flashcards from the active study material.
    """
    text = _get_study_text()
    if not text:
        return _json_error(
            "No study material is loaded. "
            "Please fetch a YouTube transcript or upload a PDF first."
        )

    result = generate_flashcards(text)

    if _is_granite_error(result):
        return _json_error(result, 502)

    return _json_ok(content=result)


@tools_bp.route("/mcqs", methods=["POST"])
def mcqs():
    """
    POST /tools/mcqs
    Generate 10 multiple-choice questions from the active study material.
    """
    text = _get_study_text()
    if not text:
        return _json_error(
            "No study material is loaded. "
            "Please fetch a YouTube transcript or upload a PDF first."
        )

    result = generate_mcqs(text)

    if _is_granite_error(result):
        return _json_error(result, 502)

    return _json_ok(content=result)


@tools_bp.route("/notes", methods=["POST"])
def notes():
    """
    POST /tools/notes
    Generate structured revision notes from the active study material.
    """
    text = _get_study_text()
    if not text:
        return _json_error(
            "No study material is loaded. "
            "Please fetch a YouTube transcript or upload a PDF first."
        )

    result = generate_notes(text)

    if _is_granite_error(result):
        return _json_error(result, 502)

    return _json_ok(content=result)


@tools_bp.route("/definitions", methods=["POST"])
def definitions():
    """
    POST /tools/definitions
    Extract key terms and definitions from the active study material.
    """
    text = _get_study_text()
    if not text:
        return _json_error(
            "No study material is loaded. "
            "Please fetch a YouTube transcript or upload a PDF first."
        )

    result = generate_definitions(text)

    if _is_granite_error(result):
        return _json_error(result, 502)

    return _json_ok(content=result)


@tools_bp.route("/download", methods=["GET"])
def download():
    """
    GET /tools/download?type=<flashcards|mcqs|notes|definitions|summary>&fmt=<md|txt>

    Download previously generated content stored in the session as a file.
    Generates fresh content on-the-fly so no stale data is served.
    """
    content_type = request.args.get("type", "").strip()
    fmt          = request.args.get("fmt", "md").strip().lower()

    if fmt not in ("md", "txt"):
        fmt = "md"

    valid_types = ("flashcards", "mcqs", "notes", "definitions", "summary")
    if content_type not in valid_types:
        return _json_error(f"Unknown content type: {content_type}", 400)

    text = _get_study_text()
    if not text:
        return _json_error(
            "No study material loaded. Please load content before downloading.", 400
        )

    # Retrieve from session cache if available; generate fresh otherwise
    cache_key = f"tools_{content_type}"
    cached    = session.get(cache_key, "")

    if not cached:
        if content_type == "flashcards":
            cached = generate_flashcards(text)
        elif content_type == "mcqs":
            cached = generate_mcqs(text)
        elif content_type == "notes":
            cached = generate_notes(text)
        elif content_type == "definitions":
            cached = generate_definitions(text)
        elif content_type == "summary":
            from services.granite_service import generate_summary
            cached = generate_summary(text)

        if _is_granite_error(cached):
            return _json_error(cached, 502)

        session[cache_key] = cached

    source = _get_source_label() or "study-material"
    safe_source = "".join(c if c.isalnum() or c in "-_" else "_" for c in source)
    filename = f"{safe_source}_{content_type}.{fmt}"

    mime = "text/markdown" if fmt == "md" else "text/plain"
    return Response(
        cached,
        mimetype=mime,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
