"""
app.py - Application entry point for Granite Study Assistant
============================================================
Initializes the Flask app, loads environment variables,
registers blueprints, and starts the development server.
"""

from flask import Flask
from dotenv import load_dotenv
from datetime import datetime
import os

# ---------------------------------------------------------------------------
# Load environment variables from .env before anything else
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

def create_app():
    """Create and configure the Flask application instance."""

    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    # ------------------------------------------------------------------
    # Load configuration from config.py
    # ------------------------------------------------------------------
    app.config.from_object("config.Config")

    # ------------------------------------------------------------------
    # Register Blueprints
    # Each blueprint lives in its own module under routes/
    # ------------------------------------------------------------------
    from routes.main    import main_bp
    from routes.youtube import youtube_bp
    from routes.pdf     import pdf_bp
    from routes.tools   import tools_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(youtube_bp)
    app.register_blueprint(pdf_bp)
    app.register_blueprint(tools_bp)

    # ------------------------------------------------------------------
    # Template context processors
    # Make `now` available in every Jinja2 template (used for copyright year)
    # ------------------------------------------------------------------
    @app.context_processor
    def inject_globals():
        return {"now": datetime.utcnow()}

    return app


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
app = create_app()

if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=debug_mode,
    )
