"""
services/tools_service.py – Study Tools AI Service
====================================================
Provides AI generation functions for Flashcards, MCQs, Study Notes,
and Definitions.

Design:
  - Builds the IBM Watsonx model the same way granite_service.py does,
    reading credentials and parameters from environment variables.
  - Does NOT modify granite_service.py (protected file).
  - Uses prompts exclusively from prompt_service.py.
  - All functions follow the same safe return convention:
      returns a string — either generated content or a human-readable
      error message (never raises).
  - Source-agnostic: works with any plain text (YouTube transcript,
    PDF text, or any other string).

Public API:
  generate_flashcards(text: str) -> str
  generate_mcqs(text: str) -> str
  generate_notes(text: str) -> str
  generate_definitions(text: str) -> str
"""

import os
import logging

from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

from services.prompt_service import (
    FLASHCARD_PROMPT,
    MCQ_PROMPT,
    NOTES_PROMPT,
    DEFINITIONS_PROMPT,
)

logger = logging.getLogger(__name__)

# Character limit fed into prompts — same guard as granite_service.py
_MAX_CHARS = 12_000


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _build_tools_model() -> ModelInference:
    """
    Build an IBM Watsonx ModelInference client configured for longer
    structured output (flashcards / MCQs need more tokens than chat).

    Credentials and model ID are read from environment variables —
    the same variables used by granite_service.py.
    """
    api_key    = os.getenv("IBM_API_KEY", "").strip()
    project_id = os.getenv("IBM_PROJECT_ID", "").strip()
    url        = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com").strip()
    model_id   = os.getenv("GRANITE_MODEL_ID", "ibm/granite-3-8b-instruct")

    missing = [v for v, k in [("IBM_API_KEY", api_key), ("IBM_PROJECT_ID", project_id)] if not k]
    if missing:
        raise EnvironmentError(
            f"Missing IBM credentials: {', '.join(missing)}. "
            "Please set them in your .env file."
        )

    params = {
        GenParams.MAX_NEW_TOKENS:     int(os.getenv("GRANITE_MAX_NEW_TOKENS", "1500")),
        GenParams.MIN_NEW_TOKENS:     int(os.getenv("GRANITE_MIN_NEW_TOKENS", "50")),
        GenParams.TEMPERATURE:        float(os.getenv("GRANITE_TEMPERATURE", "0.2")),
        GenParams.TOP_P:              float(os.getenv("GRANITE_TOP_P", "0.9")),
        GenParams.REPETITION_PENALTY: float(os.getenv("GRANITE_REPETITION_PENALTY", "1.1")),
    }

    return ModelInference(
        model_id=model_id,
        credentials=Credentials(url=url, api_key=api_key),
        project_id=project_id,
        params=params,
    )


def _call(prompt: str) -> str:
    """
    Execute a prompt against IBM Watsonx and return the raw text result.
    Raises RuntimeError or EnvironmentError — callers must catch both.
    """
    try:
        model = _build_tools_model()
        return model.generate_text(prompt=prompt).strip()
    except EnvironmentError:
        raise
    except Exception as exc:
        logger.error("IBM Watsonx tools API error: %s", exc, exc_info=True)
        raise RuntimeError(
            "IBM Granite is currently unavailable. Please try again later."
        ) from exc


def _safe_call(prompt: str, label: str) -> str:
    """
    Wrapper that catches errors from _call() and returns a friendly string.
    `label` is used only for log messages.
    """
    try:
        return _call(prompt)
    except EnvironmentError as exc:
        logger.error("%s — credential error: %s", label, exc)
        return f"Configuration error: {exc}"
    except RuntimeError as exc:
        logger.error("%s — API error: %s", label, exc)
        return str(exc)


def _truncate(text: str) -> str:
    """Truncate text to _MAX_CHARS and append a note if truncated."""
    if len(text) <= _MAX_CHARS:
        return text
    logger.info("Text truncated from %d to %d chars for %s", len(text), _MAX_CHARS, "tools")
    return text[:_MAX_CHARS] + "\n\n[Material truncated for length.]"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_flashcards(text: str) -> str:
    """
    Generate 12 Q&A flashcards from any plain-text study material.

    Args:
        text: Plain text content (transcript, PDF body, etc.)

    Returns:
        Structured flashcard text, or a human-readable error string.
    """
    if not text or not text.strip():
        return "Error: No study material is loaded. Please fetch a transcript or upload a PDF first."

    prompt = FLASHCARD_PROMPT.format(text=_truncate(text))
    return _safe_call(prompt, "generate_flashcards")


def generate_mcqs(text: str) -> str:
    """
    Generate 10 multiple-choice questions from any plain-text study material.

    Args:
        text: Plain text content (transcript, PDF body, etc.)

    Returns:
        Structured MCQ text, or a human-readable error string.
    """
    if not text or not text.strip():
        return "Error: No study material is loaded. Please fetch a transcript or upload a PDF first."

    prompt = MCQ_PROMPT.format(text=_truncate(text))
    return _safe_call(prompt, "generate_mcqs")


def generate_notes(text: str) -> str:
    """
    Generate structured revision study notes from any plain-text study material.

    Args:
        text: Plain text content (transcript, PDF body, etc.)

    Returns:
        Markdown-formatted study notes, or a human-readable error string.
    """
    if not text or not text.strip():
        return "Error: No study material is loaded. Please fetch a transcript or upload a PDF first."

    prompt = NOTES_PROMPT.format(text=_truncate(text))
    return _safe_call(prompt, "generate_notes")


def generate_definitions(text: str) -> str:
    """
    Extract important terms and definitions from any plain-text study material.

    Args:
        text: Plain text content (transcript, PDF body, etc.)

    Returns:
        A Markdown table of terms and definitions, or a human-readable error string.
    """
    if not text or not text.strip():
        return "Error: No study material is loaded. Please fetch a transcript or upload a PDF first."

    prompt = DEFINITIONS_PROMPT.format(text=_truncate(text))
    return _safe_call(prompt, "generate_definitions")
