"""
services/youtube_service.py – YouTube Transcript Extraction Service
====================================================================
Accepts a YouTube URL, validates it, extracts the video ID, fetches
the transcript, and returns a single clean text string.

Updated for youtube-transcript-api v1.x (instance-based API):
  - YouTubeTranscriptApi().fetch(video_id) replaces the deprecated
    static YouTubeTranscriptApi.get_transcript(video_id)
  - FetchedTranscript.to_raw_data() returns the same list[dict] shape
    as the old API, so _merge_transcript() is unchanged.
  - Language fallback: tries ['en'] first, then any available language.

Public API (unchanged — no other files need to change):
  get_transcript(url: str) -> tuple[str, str | None]
      Returns (transcript_text, error_message).
      On success:  (text, None)
      On failure:  ("",   "human-readable error message")
"""

import re
import logging
from typing import Optional

from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)
from youtube_transcript_api._errors import (
    CouldNotRetrieveTranscript,
    IpBlocked,
    RequestBlocked,
)

# ---------------------------------------------------------------------------
# Module-level logger
# ---------------------------------------------------------------------------
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Fallback message shown whenever the transcript cannot be retrieved for
# any reason that isn't a plain input error (no URL, bad URL, etc.).
# ---------------------------------------------------------------------------
_FALLBACK_MESSAGE = (
    "Transcript could not be retrieved. "
    "This video may not have accessible captions."
)

# ---------------------------------------------------------------------------
# Regex patterns for YouTube URL formats
# Supported:
#   https://www.youtube.com/watch?v=VIDEO_ID
#   https://youtu.be/VIDEO_ID
#   https://www.youtube.com/embed/VIDEO_ID
#   https://www.youtube.com/shorts/VIDEO_ID
# ---------------------------------------------------------------------------
_YT_PATTERNS = [
    r"(?:v=)([a-zA-Z0-9_-]{11})",       # ?v=ID
    r"youtu\.be/([a-zA-Z0-9_-]{11})",   # youtu.be/ID
    r"embed/([a-zA-Z0-9_-]{11})",        # /embed/ID
    r"shorts/([a-zA-Z0-9_-]{11})",       # /shorts/ID
]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _extract_video_id(url: str) -> Optional[str]:
    """
    Extract the 11-character YouTube video ID from a URL.

    Returns the video ID string on success, or None if no match is found.
    """
    for pattern in _YT_PATTERNS:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def _merge_transcript(raw_data: list) -> str:
    """
    Convert the raw transcript list returned by .to_raw_data() into a
    single, clean paragraph string.

    Each entry has the shape: {'text': '...', 'start': 0.0, 'duration': 3.4}
    Timestamps and excess whitespace are discarded.
    """
    parts = [entry["text"].strip() for entry in raw_data if entry.get("text")]
    text  = " ".join(parts)

    # Normalise multiple spaces / line-breaks to a single space
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _fetch_raw_data(video_id: str) -> list:
    """
    Fetch transcript data using the v1.x instance-based API.

    Strategy:
      1. Try English ('en') first — covers the majority of videos.
      2. If that raises NoTranscriptFound, retry without a language
         constraint by listing available transcripts and fetching the
         first one (auto-generated or manual, any language).

    Returns the raw list[dict] from FetchedTranscript.to_raw_data().

    Raises any youtube_transcript_api exception so the caller can map
    it to a user-friendly message.
    """
    api = YouTubeTranscriptApi()

    try:
        # Attempt 1: prefer English
        fetched = api.fetch(video_id, languages=["en"])
        return fetched.to_raw_data()

    except NoTranscriptFound:
        logger.info(
            "No English transcript for %s — retrying with any available language.",
            video_id,
        )

    # Attempt 2: pick whatever language is available
    transcript_list = api.list(video_id)         # raises VideoUnavailable, etc.
    first_transcript = next(iter(transcript_list))
    fetched = first_transcript.fetch()
    return fetched.to_raw_data()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_transcript(url: str) -> tuple[str, Optional[str]]:
    """
    Fetch and clean the transcript for a YouTube video URL.

    Args:
        url: Any supported YouTube URL format.

    Returns:
        A tuple of (transcript_text, error_message).
        - On success: (non-empty string, None)
        - On failure: ("", human-readable error string)
    """
    # ── 1. Basic input validation ──────────────────────────────────────
    if not url or not url.strip():
        return "", "Please enter a YouTube URL."

    url = url.strip()

    # Loose domain check — must contain a recognised YouTube domain token.
    # Use word-boundary logic: check for 'youtube.com' or 'youtu.be' to avoid
    # matching arbitrary strings that merely contain the word "youtube".
    _is_yt = "youtube.com" in url or "youtu.be" in url
    if not _is_yt:
        return "", "That doesn't look like a valid YouTube URL. Please try again."

    # ── 2. Extract video ID ────────────────────────────────────────────
    video_id = _extract_video_id(url)
    if not video_id:
        return "", (
            "Could not extract a video ID from the URL. "
            "Please paste a standard YouTube link such as: "
            "https://www.youtube.com/watch?v=VIDEO_ID"
        )

    logger.info("Fetching transcript for video ID: %s", video_id)

    # ── 3. Fetch transcript (v1.x instance-based API) ──────────────────
    try:
        raw_data = _fetch_raw_data(video_id)

    except VideoUnavailable:
        return "", (
            "This video is unavailable. It may have been removed or made private."
        )

    except TranscriptsDisabled:
        return "", (
            "Transcripts are disabled for this video. "
            "The video owner has turned off captions."
        )

    except NoTranscriptFound:
        # Raised by attempt 2 when api.list() finds nothing at all
        return "", (
            "No transcript was found for this video. "
            "Try a video that has auto-generated or manual captions enabled."
        )

    except IpBlocked:
        logger.warning("IP blocked by YouTube for video ID: %s", video_id)
        return "", _FALLBACK_MESSAGE

    except RequestBlocked:
        logger.warning("Request blocked by YouTube for video ID: %s", video_id)
        return "", _FALLBACK_MESSAGE

    except CouldNotRetrieveTranscript as exc:
        # Base class for all retrieval failures not caught above
        logger.warning(
            "Could not retrieve transcript for %s: %s",
            video_id,
            type(exc).__name__,
        )
        return "", _FALLBACK_MESSAGE

    except Exception as exc:
        logger.error(
            "Unexpected error fetching transcript for %s: %s",
            video_id,
            exc,
            exc_info=True,
        )
        return "", (
            "An unexpected error occurred while fetching the transcript. "
            "Please check your internet connection and try again."
        )

    # ── 4. Validate and clean ──────────────────────────────────────────
    if not raw_data:
        return "", _FALLBACK_MESSAGE

    clean_text = _merge_transcript(raw_data)

    if not clean_text:
        return "", _FALLBACK_MESSAGE

    logger.info(
        "Transcript fetched successfully: %d characters, video ID: %s",
        len(clean_text),
        video_id,
    )

    return clean_text, None
