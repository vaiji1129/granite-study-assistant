"""
routes/youtube.py – YouTube Learning Assistant Blueprint
=========================================================
Handles all routes for the YouTube feature:
  GET  /youtube          – Render the YouTube assistant page
  POST /youtube/transcript  – Fetch and store transcript in session
  POST /youtube/summary     – Generate AI summary from session transcript
  POST /youtube/chat        – Answer a question from session transcript

Business logic lives entirely in services/.
This file only handles HTTP plumbing.
"""

import logging
from flask import (
    Blueprint,
    render_template,
    request,
    session,
    jsonify,
)

from services.youtube_service import get_transcript
from services.granite_service  import generate_summary, answer_question

# ---------------------------------------------------------------------------
# Blueprint definition
# ---------------------------------------------------------------------------
youtube_bp = Blueprint("youtube", __name__, url_prefix="/youtube")

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper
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

@youtube_bp.route("/", methods=["GET"])
def index():
    """
    Render the YouTube Learning Assistant page.
    Passes any existing session transcript and chat history to the template.
    """
    transcript   = session.get("yt_transcript", "")
    chat_history = session.get("yt_chat_history", [])
    return render_template(
        "youtube.html",
        transcript=transcript,
        chat_history=chat_history,
    )


@youtube_bp.route("/transcript", methods=["POST"])
def get_transcript_route():
    """
    POST  /youtube/transcript
    Body (JSON): { "url": "<YouTube URL>" }

    Fetches the transcript for the given URL, stores it in the session,
    and returns it as JSON.
    """
    data = request.get_json(silent=True) or {}
    url  = data.get("url", "").strip()

    transcript, error = get_transcript(url)

    if error:
        logger.warning("Transcript fetch failed: %s", error)
        return _json_error(error)

    # Store in session so summary and chat can reuse it
    session["yt_transcript"]   = transcript
    session["yt_chat_history"] = []   # reset chat when new video is loaded

    return _json_ok(transcript=transcript)


@youtube_bp.route("/summary", methods=["POST"])
def get_summary():
    """
    POST  /youtube/summary
    Requires a transcript to be stored in the session already.

    Calls the Granite service to generate a structured study summary.
    """
    transcript = session.get("yt_transcript", "")

    if not transcript:
        return _json_error(
            "No transcript loaded. Please fetch a transcript first.", 400
        )

    summary = generate_summary(transcript)

    # Surface Granite credential / API errors as 502
    if summary.startswith("Configuration error:") or summary.startswith("IBM Granite"):
        return _json_error(summary, 502)

    return _json_ok(summary=summary)


@youtube_bp.route("/chat", methods=["POST"])
def chat():
    """
    POST  /youtube/chat
    Body (JSON): { "question": "<user question>" }

    Answers the question using ONLY the session transcript.
    Appends the exchange to the session chat history.
    """
    data     = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()

    transcript = session.get("yt_transcript", "")

    if not transcript:
        return _json_error(
            "No transcript loaded. Please fetch a transcript first.", 400
        )

    if not question:
        return _json_error("Please enter a question.", 400)

    answer = answer_question(transcript, question)

    # Surface Granite credential / API errors as 502
    if answer.startswith("Configuration error:") or answer.startswith("IBM Granite"):
        return _json_error(answer, 502)

    # Append to session chat history (no database)
    history = session.get("yt_chat_history", [])
    history.append({"question": question, "answer": answer})
    session["yt_chat_history"] = history

    return _json_ok(answer=answer)
