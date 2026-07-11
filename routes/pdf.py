"""
routes/pdf.py – PDF Learning Assistant Blueprint
=================================================
Handles all routes for the PDF feature:
  GET  /pdf          – Render the PDF assistant page
  POST /pdf/upload   – Upload, extract and store PDF text in session
  POST /pdf/summary  – Generate AI summary from session PDF text
  POST /pdf/chat     – Answer a question from session PDF text

Business logic lives entirely in services/.
Reuses granite_service.generate_summary() and granite_service.answer_question()
— the same functions used by the YouTube feature.
"""

import logging
import os
from flask import (
    Blueprint,
    render_template,
    request,
    session,
    jsonify,
)

from services.pdf_service     import extract_text
from services.granite_service import generate_summary, answer_question

# ---------------------------------------------------------------------------
# Blueprint definition
# ---------------------------------------------------------------------------
pdf_bp = Blueprint("pdf", __name__, url_prefix="/pdf")

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers  (identical contract to routes/youtube.py)
# ---------------------------------------------------------------------------

def _json_error(message: str, status: int = 400):
    """Return a consistent JSON error envelope."""
    return jsonify({"success": False, "error": message}), status


def _json_ok(**data):
    """Return a consistent JSON success envelope."""
    return jsonify({"success": True, **data})


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@pdf_bp.route("/", methods=["GET"])
def index():
    """
    Render the PDF Learning Assistant page.
    Passes any existing session PDF text, metadata, and chat history to the template.
    """
    pdf_text     = session.get("pdf_text", "")
    pdf_meta     = session.get("pdf_meta", {})
    chat_history = session.get("pdf_chat_history", [])
    return render_template(
        "pdf.html",
        pdf_text=pdf_text,
        pdf_meta=pdf_meta,
        chat_history=chat_history,
    )


@pdf_bp.route("/upload", methods=["POST"])
def upload():
    """
    POST  /pdf/upload
    Multipart form field: pdf  (file)

    Validates and extracts text from the uploaded PDF, stores it in the
    session, and returns text + metadata as JSON.
    """
    if "pdf" not in request.files:
        return _json_error("No file was included in the request.")

    uploaded_file = request.files["pdf"]

    if uploaded_file.filename == "":
        return _json_error("No file was selected. Please choose a PDF to upload.")

    text, error, metadata = extract_text(uploaded_file, uploaded_file.filename)

    if error:
        logger.warning("PDF extraction failed: %s", error)
        return _json_error(error)

    # Store in session — reset chat history when a new document is loaded
    # session["pdf_text"]         = text
    # print("=" * 60)
    # print("UPLOAD")
    # print("Stored characters:", len(session["pdf_text"]))
    # print("=" * 60)
    # session["pdf_meta"]         = metadata
    # session["pdf_chat_history"] = []

    TEMP_DIR = "temp"
    os.makedirs(TEMP_DIR, exist_ok=True)

    text_file = os.path.join(TEMP_DIR, "current_pdf.txt")

    with open(text_file, "w", encoding="utf-8") as f:
        f.write(text)

    session["pdf_meta"] = metadata
    session["pdf_chat_history"] = []

    return _json_ok(
        text=text,
        metadata=metadata,
    )


@pdf_bp.route("/summary", methods=["POST"])
def get_summary():
    """
    POST  /pdf/summary
    Requires PDF text to be stored in the session already.

    Calls the shared Granite service to generate a structured study summary.
    """
    # pdf_text = session.get("pdf_text", "")
    # print("=" * 60)
    # print("SUMMARY")
    # print("Characters in session:", len(pdf_text))
    # print("=" * 60)
    text_file = os.path.join("temp", "current_pdf.txt")

    if not os.path.exists(text_file):
        return _json_error(
            "No document loaded. Please upload a PDF first.",
            400
        )

    with open(text_file, "r", encoding="utf-8") as f:
        pdf_text = f.read()

    if not pdf_text:
        return _json_error(
            "No document loaded. Please upload a PDF first.", 400
        )

    summary = generate_summary(pdf_text)

    if summary.startswith("Configuration error:") or summary.startswith("IBM Granite"):
        return _json_error(summary, 502)

    return _json_ok(summary=summary)


@pdf_bp.route("/chat", methods=["POST"])
def chat():
    """
    POST  /pdf/chat
    Body (JSON): { "question": "<user question>" }

    Answers the question using ONLY the session PDF text.
    Appends the exchange to the session chat history.
    """
    data     = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()

    # pdf_text = session.get("pdf_text", "")
    text_file = os.path.join("temp", "current_pdf.txt")

    if not os.path.exists(text_file):
        return _json_error(
            "No document loaded. Please upload a PDF first.",
            400
        )

    with open(text_file, "r", encoding="utf-8") as f:
        pdf_text = f.read()

    if not pdf_text:
        return _json_error(
            "No document loaded. Please upload a PDF first.", 400
        )

    if not question:
        return _json_error("Please enter a question.", 400)

    answer = answer_question(pdf_text, question)

    if answer.startswith("Configuration error:") or answer.startswith("IBM Granite"):
        return _json_error(answer, 502)

    # Append to session chat history (no database)
    history = session.get("pdf_chat_history", [])
    history.append({"question": question, "answer": answer})
    session["pdf_chat_history"] = history

    return _json_ok(answer=answer)
