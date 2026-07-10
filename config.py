"""
config.py - Application Configuration
======================================
Central place for all configuration values.
Values are read from environment variables (set via .env).

Phase 2 additions:
  - IBM Granite model ID constant
  - Watsonx generation parameters
"""

import os


class Config:
    """Base configuration shared by all environments."""

    # ------------------------------------------------------------------
    # Core Flask settings
    # ------------------------------------------------------------------
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"

    # ------------------------------------------------------------------
    # Upload / temp directories
    # ------------------------------------------------------------------
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
    TEMP_FOLDER   = os.path.join(os.path.dirname(__file__), "temp")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB upload limit

    # ------------------------------------------------------------------
    # Allowed file extensions (Phase 3+ PDF uploads)
    # ------------------------------------------------------------------
    ALLOWED_EXTENSIONS = {"pdf"}

    # ------------------------------------------------------------------
    # IBM Watsonx / Granite credentials  (loaded from .env)
    # ------------------------------------------------------------------
    IBM_API_KEY      = os.getenv("IBM_API_KEY", "")
    IBM_PROJECT_ID   = os.getenv("IBM_PROJECT_ID", "")
    IBM_WATSONX_URL  = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

    # ------------------------------------------------------------------
    # IBM Granite model configuration
    # Change the model ID here once to affect the entire application.
    # Available Granite models (as of 2024):
    #   ibm/granite-13b-instruct-v2
    #   ibm/granite-3-8b-instruct
    # ------------------------------------------------------------------
    GRANITE_MODEL_ID = os.getenv("GRANITE_MODEL_ID", "ibm/granite-3-8b-instruct")

    # ------------------------------------------------------------------
    # Watsonx text generation parameters
    # These defaults are conservative – override per-use-case if needed.
    # ------------------------------------------------------------------
    GRANITE_MAX_NEW_TOKENS  = int(os.getenv("GRANITE_MAX_NEW_TOKENS", "1024"))
    GRANITE_MIN_NEW_TOKENS  = int(os.getenv("GRANITE_MIN_NEW_TOKENS", "50"))
    GRANITE_TEMPERATURE     = float(os.getenv("GRANITE_TEMPERATURE", "0.3"))
    GRANITE_TOP_P           = float(os.getenv("GRANITE_TOP_P", "0.9"))
    GRANITE_REPETITION_PENALTY = float(os.getenv("GRANITE_REPETITION_PENALTY", "1.1"))


class DevelopmentConfig(Config):
    """Development-specific overrides."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific overrides."""
    DEBUG = False


# ---------------------------------------------------------------------------
# Configuration map – used if you want to switch via FLASK_ENV
# ---------------------------------------------------------------------------
config_map = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
    "default":     DevelopmentConfig,
}
