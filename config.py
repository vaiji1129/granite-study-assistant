"""
config.py - Application Configuration
======================================
Central place for all configuration values.
Values are read from environment variables (set via .env).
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
    TEMP_FOLDER = os.path.join(os.path.dirname(__file__), "temp")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB upload limit

    # ------------------------------------------------------------------
    # Allowed file extensions (for future Phase 2+ PDF uploads)
    # ------------------------------------------------------------------
    ALLOWED_EXTENSIONS = {"pdf"}

    # ------------------------------------------------------------------
    # IBM Watsonx / Granite placeholders  (populated in Phase 2+)
    # ------------------------------------------------------------------
    IBM_API_KEY = os.getenv("IBM_API_KEY", "")
    IBM_PROJECT_ID = os.getenv("IBM_PROJECT_ID", "")
    IBM_WATSONX_URL = os.getenv("IBM_WATSONX_URL", "")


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
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
