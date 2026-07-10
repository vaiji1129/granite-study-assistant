"""
services/prompt_service.py – Centralised Prompt Templates
==========================================================
All prompts used by the application are defined here.

Rules:
  - NEVER hardcode prompts inside routes or service methods.
  - NEVER put business logic in this file; it is data only.
  - Use Python f-strings / .format() at call-site to inject variables.

Future phases (PDF, flashcards, etc.) should add their prompts here.
"""


# ---------------------------------------------------------------------------
# Summary prompt
# ---------------------------------------------------------------------------
# Accepts one placeholder:  {transcript}
# ---------------------------------------------------------------------------
SUMMARY_PROMPT = """\
You are an expert educational content analyser.

Below is the full transcript of a YouTube video. Analyse it thoroughly and \
produce a well-structured study guide using EXACTLY the following headings:

## Concise Summary
Write a 3–5 sentence overview of the video.

## Main Topics
List the primary subjects covered (bullet points).

## Important Concepts
Explain the key ideas or terms introduced (bullet points with brief explanation).

## Learning Objectives
What should a student understand or be able to do after watching? (numbered list)

## Key Takeaways
The 3–5 most important points to remember (bullet points).

---
TRANSCRIPT:
{transcript}
---

Respond ONLY with the formatted study guide. Do not repeat the transcript. \
Do not add any preamble like "Here is the summary".
"""


# ---------------------------------------------------------------------------
# Chat / Q&A prompt
# ---------------------------------------------------------------------------
# Accepts two placeholders:  {transcript}  {question}
# ---------------------------------------------------------------------------
CHAT_PROMPT = """\
You are an educational AI assistant. Your ONLY knowledge source is the \
transcript provided below.

Rules you MUST follow:
1. Answer ONLY using information that is explicitly present in the transcript.
2. If the answer is not in the transcript, respond exactly with:
   "This topic is not discussed in the uploaded video."
3. Never invent facts or use outside knowledge.
4. Keep answers concise, clear, and educational in tone.

---
TRANSCRIPT:
{transcript}
---

USER QUESTION: {question}

ANSWER:"""
