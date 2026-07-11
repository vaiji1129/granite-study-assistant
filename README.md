# Granite Study Assistant

> **AI-powered learning assistant using IBM Granite** — Production Release

---

## Project Overview

Granite Study Assistant is a production-ready Flask web application that helps students learn more effectively using IBM Granite AI. It supports YouTube video analysis, PDF document analysis, AI-generated study tools (flashcards, MCQs, study notes, definitions), and session-based AI chat — all powered by IBM Watsonx.ai.

---

## Live Demo

🌐 Render Deployment:
https://granite-study-assistant.onrender.com

> **Note:** The application is fully functional when run locally. The YouTube transcript feature may have limited functionality on the deployed version because some cloud hosting providers (including Render) can have their IP addresses restricted by YouTube, preventing transcript retrieval. This limitation is external to the application and does not affect local execution.

## Features

| Feature | Description | Status |
|---|---|---|
| **YouTube Learning** | Paste a YouTube URL → fetch transcript → AI summary → chat | ✅ Live |
| **PDF Learning** | Upload a PDF → extract text → AI summary → chat | ✅ Live |
| **Flashcard Generator** | 12 Q&A flashcards from any loaded study material | ✅ Live |
| **MCQ Quiz Generator** | 10 multiple-choice questions with answers & explanations | ✅ Live |
| **Study Notes** | Key concepts, formulas, revision bullets, misconceptions | ✅ Live |
| **Definitions Extractor** | Alphabetical glossary table from study material | ✅ Live |
| **Download** | Export any generated content as `.md` or `.txt` | ✅ Live |

---

## IBM Technologies Used

| Technology | Purpose |
|---|---|
| **IBM Watsonx.ai** | AI inference platform |
| **IBM Granite (`meta-llama/llama-3-3-70b-instruct`)** | Foundation model used for summarization, Q&A, and study tool generation |
| **IBM Cloud API Key** | Authentication |
| **IBM Watsonx Project ID** | Project scoping for model access |

---

## System Architecture

![System Architecture](docs/Architecture.png)

## Folder Structure

```
Granite-Study-Assistant/
│
├── app.py                        # Application entry point + blueprint registry
├── config.py                     # Centralised configuration (reads from .env)
├── .env                          # Local secrets — NEVER commit this file
├── .env.example                  # Safe credentials template
├── requirements.txt              # Python dependencies
├── README.md                     # This file
│
├── routes/
│   ├── __init__.py
│   ├── main.py                   # Home & About routes
│   ├── youtube.py                # /youtube/* routes
│   ├── pdf.py                    # /pdf/* routes
│   └── tools.py                  # /tools/* routes (flashcards, MCQs, notes, defs, download)
│
├── services/
│   ├── __init__.py
│   ├── granite_service.py        # IBM Watsonx AI — summary & chat
│   ├── youtube_service.py        # YouTube transcript extraction
│   ├── pdf_service.py            # PDF upload & text extraction (PyMuPDF)
│   ├── tools_service.py          # Flashcards, MCQs, study notes, definitions
│   └── prompt_service.py         # All prompt templates (single source of truth)
│
├── utils/
│   └── __init__.py
│
├── templates/
│   ├── base.html                 # Master layout (navbar, footer)
│   ├── index.html                # Homepage / landing page
│   ├── about.html                # About page
│   ├── youtube.html              # YouTube Learning Assistant
│   ├── pdf.html                  # PDF Learning Assistant
│   └── tools.html                # AI Study Tools (flashcards, MCQs, notes, defs)
│
├── static/
│   ├── css/style.css             # Global custom styles
│   ├── js/main.js                # Global JS initialisation
│   └── images/                   # Logo and asset placeholder
│
├── uploads/                      # Reserved for future file uploads
└── temp/                         # Temporary PDF text storage
    └── current_pdf.txt           # Currently active PDF text (runtime only)
```

---

## Setup Instructions

### Prerequisites

- Python 3.11 or higher
- pip
- An IBM Cloud account with access to IBM Watsonx.ai
- An IBM Watsonx project with the Granite model enabled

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
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```ini
SECRET_KEY=your-secret-key-here
FLASK_DEBUG=true
PORT=5000

IBM_API_KEY=your-ibm-api-key
IBM_PROJECT_ID=your-watsonx-project-id
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

---

## Environment Variables

| Variable | Description | Required |
|---|---|---|
| `SECRET_KEY` | Flask session secret key | Yes |
| `FLASK_DEBUG` | Enable debug mode (`true`/`false`) | Yes |
| `PORT` | Server port (default `5000`) | No |
| `IBM_API_KEY` | IBM Cloud API key | Yes |
| `IBM_PROJECT_ID` | IBM Watsonx project ID | Yes |
| `IBM_WATSONX_URL` | IBM Watsonx endpoint (default: `https://us-south.ml.cloud.ibm.com`) | No |
| `GRANITE_MODEL_ID` | Granite model ID (default: `ibm/granite-3-8b-instruct`) | No |
| `GRANITE_MAX_NEW_TOKENS` | Max tokens per generation (default: `1500`) | No |
| `GRANITE_TEMPERATURE` | Sampling temperature (default: `0.2`) | No |

---

## Run Locally

```bash
git clone <repository-url>

cd Granite-Study-Assistant

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

python app.py

### Production server (Gunicorn)

```bash
gunicorn -w 2 -b 0.0.0.0:5000 app:app
```

---

## How to Deploy

### Option A — Render (Free Tier)

1. Push the repository to GitHub.
2. Create a new **Web Service** on [render.com](https://render.com).
3. Set the **Build Command**: `pip install -r requirements.txt`
4. Set the **Start Command**: `gunicorn -w 2 -b 0.0.0.0:$PORT app:app`
5. Add all environment variables from the table above in the Render dashboard.
6. Set **Python Version** to `3.11` in the environment settings.

### Option B — IBM Cloud Code Engine (Lite)

1. Install the IBM Cloud CLI and the Code Engine plugin.
2. Build and push your Docker image, or use the buildpack deploy:

```bash
ibmcloud ce application create \
  --name granite-study-assistant \
  --build-source . \
  --strategy buildpacks \
  --env IBM_API_KEY=your-key \
  --env IBM_PROJECT_ID=your-project \
  --env SECRET_KEY=your-secret \
  --port 5000
```

### Procfile (Heroku / Render compatibility)

```
web: gunicorn -w 2 -b 0.0.0.0:$PORT app:app
```

---

## Screenshots

### Home Page

![Home](docs/screen_shots/home_page/home1.png)

### YouTube Learning

![YouTube](docs/screen_shots/youtube_page/youtube1.png)

### PDF Learning

![PDF](docs/screen_shots/pdf_learning_page/pdf_learning1.png)

### AI Study Tools

![Study Tools](docs/screen_shots/study_tools_page/study_tool1.png)

---

## Documentation

- 📊 Project Presentation: [ProjectPresentation.pptx](docs/ProjectPresentation.pptx)

## License

MIT License — see `LICENSE` for details.
