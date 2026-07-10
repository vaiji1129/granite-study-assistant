"""
routes/main.py - Main Blueprint
================================
Handles the primary public-facing routes (Home, About, etc.).
Additional feature routes (YouTube, PDF, Chat) will be added in future phases
as separate blueprints.
"""

from flask import Blueprint, render_template

# ---------------------------------------------------------------------------
# Blueprint definition
# ---------------------------------------------------------------------------
main_bp = Blueprint(
    "main",    # Blueprint name (used in url_for calls)
    __name__,  # Import name
)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@main_bp.route("/")
def index():
    """Render the homepage / landing page."""
    return render_template("index.html")


@main_bp.route("/about")
def about():
    """About page placeholder – full content added in a future phase."""
    return render_template("about.html")
