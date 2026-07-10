# Granite Study Assistant

> **AI-powered learning assistant using IBM Granite** — Phase 1 skeleton

---

## Project Overview

Granite Study Assistant is a modular, production-ready Flask web application designed to help students learn more effectively using AI. The application will eventually support YouTube video summarisation, PDF document analysis, an AI chat interface powered by IBM Granite, and auto-generated flashcards and quizzes.

**This repository contains Phase 1** — the complete project skeleton with a fully responsive Bootstrap 5 frontend and a clean, modular Flask architecture. No AI or external API integration is included yet.

---

## Folder Structure

```
Granite-Study-Assistant/
│
├── app.py                  # Application entry point
├── config.py               # Centralised configuration (reads from .env)
├── .env                    # Local secrets — never commit this file
├── .env.example            # Safe template for environment variables
├── requirements.txt        # Python dependencies
├── README.md               # This file
│
├── routes/                 # Flask Blueprints (one file per feature area)
│   ├── __init__.py
│   └── main.py             # Home & About routes
│
├── services/               # Business logic / external API wrappers (Phase 2+)
│   └── __init__.py
│
├── utils/                  # Shared helper functions (Phase 2+)
│   └── __init__.py
│
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Master layout (navbar, footer, meta)
│   ├── index.html          # Homepage / landing page
│   └── about.html          # About page placeholder
│
├── static/
│   ├── css/
│   │   └── style.css       # Global custom styles
│   ├── js/
│   │   └── main.js         # Global JavaScript initialisation
│   └── images/             # Project images / logo assets
│
├── uploads/                # User-uploaded files (Phase 2+ PDF support)
│   └── .gitkeep
│
└── temp/                   # Temporary processing files (Phase 2+)
    └── .gitkeep
```

---

## Prerequisites

- Python 3.11 or higher
- pip (comes with Python)
- Git

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/granite-study-assistant.git
cd granite-study-assistant
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
# Copy the example file
cp .env.example .env

# Open .env and set your values (IBM credentials not needed for Phase 1)
```

---

## Running the Application

```bash
python app.py
```

The development server starts at **http://localhost:5000**

To stop the server press `Ctrl + C`.

---

## Environment Variables

| Variable | Description | Required |
|---|---|---|
| `SECRET_KEY` | Flask session secret | Phase 1 |
| `FLASK_DEBUG` | Enable debug mode (`true` / `false`) | Phase 1 |
| `PORT` | Port to listen on (default `5000`) | Phase 1 |
| `IBM_API_KEY` | IBM Cloud API key | Phase 2+ |
| `IBM_PROJECT_ID` | IBM Watsonx project ID | Phase 2+ |
| `IBM_WATSONX_URL` | IBM Watsonx inference endpoint | Phase 2+ |

---

## Development Roadmap

| Phase | Feature | Status |
|---|---|---|
| **1** | Project skeleton, Bootstrap 5 UI, Flask blueprints | ✅ Complete |
| **2** | IBM Granite LLM integration via Watsonx | 🔜 Planned |
| **3** | YouTube transcript extraction and AI summarisation | 🔜 Planned |
| **4** | PDF upload, parsing, and AI analysis | 🔜 Planned |
| **5** | AI Chat interface (Granite-powered Q&A) | 🔜 Planned |
| **6** | Auto-generated flashcards and quizzes | 🔜 Planned |
| **7** | User accounts and progress tracking | 🔜 Planned |

---

## Tech Stack

- **Backend:** Python 3.11, Flask 3, python-dotenv
- **Frontend:** Bootstrap 5, Bootstrap Icons, Vanilla JavaScript
- **Templating:** Jinja2
- **Future AI:** IBM Granite via IBM Watsonx

---

## Contributing

Pull requests are welcome. Please open an issue first to discuss the change you would like to make.

---

## License

MIT License — see `LICENSE` for details.
