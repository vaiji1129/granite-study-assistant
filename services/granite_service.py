"""
services/granite_service.py – IBM Watsonx.ai / Granite AI Service
==================================================================
Provides reusable AI methods that work with ANY plain-text input.

Design goals:
  - Decoupled from YouTube, PDF, or any other data source.
  - Single place for all IBM API communication.
  - Credentials and model config read from config.py / env.
  - Clean error messages returned instead of raw exceptions.

Public API (importable by any route or future service):
  generate_summary(text: str) -> str
  answer_question(context: str, question: str) -> str
"""

import os
import logging
from typing import Optional

from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

from services.prompt_service import SUMMARY_PROMPT, CHAT_PROMPT

# ---------------------------------------------------------------------------
# Module-level logger
# ---------------------------------------------------------------------------
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get_credentials() -> tuple[str, str, str]:
    """
    Read IBM credentials from environment variables.

    Returns:
        Tuple of (api_key, project_id, url)

    Raises:
        EnvironmentError: if any required variable is missing or empty.
    """
    api_key    = os.getenv("IBM_API_KEY", "").strip()
    project_id = os.getenv("IBM_PROJECT_ID", "").strip()
    url        = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com").strip()

    missing = []
    if not api_key:
        missing.append("IBM_API_KEY")
    if not project_id:
        missing.append("IBM_PROJECT_ID")

    if missing:
        raise EnvironmentError(
            f"Missing IBM credentials: {', '.join(missing)}. "
            "Please set them in your .env file."
        )

    return api_key, project_id, url


def _build_model() -> ModelInference:
    """
    Instantiate and return a configured IBM Watsonx ModelInference client.
    Model ID and generation parameters are read from environment / config.
    """
    api_key, project_id, url = _get_credentials()

    model_id = os.getenv("GRANITE_MODEL_ID", "ibm/granite-3-8b-instruct")

    params = {
        GenParams.MAX_NEW_TOKENS:       int(os.getenv("GRANITE_MAX_NEW_TOKENS", "1024")),
        GenParams.MIN_NEW_TOKENS:       int(os.getenv("GRANITE_MIN_NEW_TOKENS", "50")),
        GenParams.TEMPERATURE:          float(os.getenv("GRANITE_TEMPERATURE", "0.3")),
        GenParams.TOP_P:                float(os.getenv("GRANITE_TOP_P", "0.9")),
        GenParams.REPETITION_PENALTY:   float(os.getenv("GRANITE_REPETITION_PENALTY", "1.1")),
    }

    credentials = Credentials(
        url=url,
        api_key=api_key,
    )

    model = ModelInference(
        model_id=model_id,
        credentials=credentials,
        project_id=project_id,
        params=params,
    )

    return model


def _call_model(prompt: str) -> str:
    """
    Low-level call to the Watsonx inference API.

    Args:
        prompt: The fully-formed prompt string to send.

    Returns:
        The generated text string from IBM Granite.

    Raises:
        RuntimeError: wrapping any IBM API or network error.
    """
    try:
        model  = _build_model()
        result = model.generate_text(prompt=prompt)
        return result.strip()

    except EnvironmentError as exc:
        # Credential problems – surface cleanly
        logger.error("Credential error: %s", exc)
        raise

    # except Exception as exc:
    #     logger.error("IBM Watsonx API error: %s", exc, exc_info=True)
    #     raise RuntimeError(
    #         "IBM Granite is currently unavailable. Please try again later."
    #     ) from exc

    except Exception as e:
        import traceback

        traceback.print_exc()

        return f"""
    DEBUG ERROR

    {type(e).__name__}

    {str(e)}
    """


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_summary(text: str) -> str:
    """
    Generate a structured study-guide summary for any given text.

    This method is intentionally source-agnostic: it works equally well
    for YouTube transcripts, PDF text, or any other plain-text input.

    Args:
        text: Plain text to summarise (e.g. a transcript or document body).

    Returns:
        A Markdown-formatted study guide string.
        On error, returns a human-readable error message string (never raises).
    """
    if not text or not text.strip():
        return "Error: No text was provided for summarisation."

    # Truncate extremely long transcripts to avoid token limits.
    # 12,000 characters ≈ ~3,000 tokens — safe for most Granite models.
    MAX_CHARS = 12_000
    truncated = text[:MAX_CHARS]
    if len(text) > MAX_CHARS:
        truncated += "\n\n[Transcript truncated for length.]"
        logger.info("Transcript truncated from %d to %d characters.", len(text), MAX_CHARS)

    prompt = SUMMARY_PROMPT.format(transcript=truncated)

    try:
        return _call_model(prompt)
    except EnvironmentError as exc:
        return f"Configuration error: {exc}"
    except RuntimeError as exc:
        return str(exc)


def answer_question(context: str, question: str) -> str:
    """
    Answer a question using ONLY the supplied context text.

    The underlying prompt strictly instructs Granite to refuse any question
    whose answer is not present in the context.

    This method is source-agnostic: the same function works for
    YouTube transcripts, PDF documents, or any other text.

    Args:
        context:  The reference text the model must stay grounded in.
        question: The user's free-text question.

    Returns:
        A string answer grounded in the context.
        On error, returns a human-readable error message string (never raises).
    """
    if not context or not context.strip():
        return "Error: No transcript or document is loaded. Please fetch content first."

    if not question or not question.strip():
        return "Error: Please enter a question."

    # Same truncation guard as generate_summary
    MAX_CHARS = 12_000
    truncated_context = context[:MAX_CHARS]

    prompt = CHAT_PROMPT.format(
        transcript=truncated_context,
        question=question.strip(),
    )

    try:
        return _call_model(prompt)
    except EnvironmentError as exc:
        return f"Configuration error: {exc}"
    except RuntimeError as exc:
        return str(exc)
