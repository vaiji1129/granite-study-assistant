"""
services/prompt_service.py – Centralised Prompt Templates
==========================================================
All prompts used by the application are defined here.

Rules:
  - NEVER hardcode prompts inside routes or service methods.
  - NEVER put business logic in this file; it is data only.
  - Use Python .format() at the call-site to inject variables.

Final phase additions: FLASHCARD_PROMPT, MCQ_PROMPT,
NOTES_PROMPT, DEFINITIONS_PROMPT.
"""

# ---------------------------------------------------------------------------
# Summary Prompt
# ---------------------------------------------------------------------------

SUMMARY_PROMPT = """
You are an expert educational AI tutor.

Below is the study material provided by the user.

Analyze it thoroughly and generate a structured study guide using EXACTLY the following headings.

## Concise Summary
Write a clear 3–5 sentence summary.

## Main Topics
List the major topics covered as bullet points.

## Important Concepts
Explain the important concepts using concise bullet points.

## Learning Objectives
List what a student should understand after studying this material.

## Key Takeaways
List the most important points to remember.

------------------------------------------------
STUDY MATERIAL

{transcript}

------------------------------------------------

Respond ONLY with the formatted study guide.

Do NOT repeat the study material.

Do NOT add introductions like
"Here is your summary."

Return Markdown only.
"""

# ---------------------------------------------------------------------------
# Chat Prompt
# ---------------------------------------------------------------------------

CHAT_PROMPT = """
You are an educational assistant.

Use ONLY the study material below to answer the user's question.

Study Material:
----------------
{transcript}
----------------

Question:
{question}

Instructions:

- Answer in 2-6 sentences.
- If the answer is not found in the study material, reply EXACTLY:

This information is not available in the provided study material.

Output ONLY the answer.
"""

# ---------------------------------------------------------------------------
# Flashcard Prompt
# ---------------------------------------------------------------------------
# Accepts one placeholder: {text}
# Returns 5 flashcards as a numbered Markdown list.
# Format per card:
#   Q: <question>
#   A: <answer>
# ---------------------------------------------------------------------------

FLASHCARD_PROMPT = """\
You are an expert educational content creator.

Study the material below and generate exactly 5 flashcards that cover the \
most important concepts, terms, and ideas.

Return EXACTLY this format.

1.
Q: ...

A: ...

2.
Q: ...

A: ...

3.
Q: ...

A: ...

4.
Q: ...

A: ...

5.
Q: ...

A: ...

Stop immediately after Flashcard 5.
Do not generate notes.
Do not explain your reasoning.
Do not repeat cards.
Do not continue writing.
- Each question must be clear and self-contained.
- Each answer must be concise (1-3 sentences maximum).
- Cover a wide range of topics from the material.
- Do NOT add any preamble, headings, or commentary outside the cards.

------------------------------------------------
STUDY MATERIAL:
{text}
------------------------------------------------

Return ONLY the five flashcards.

Stop immediately after card 5.
"""

# ---------------------------------------------------------------------------
# MCQ Prompt
# ---------------------------------------------------------------------------
# Accepts one placeholder: {text}
# Returns 5 MCQs in a strict structured format.
# ---------------------------------------------------------------------------

MCQ_PROMPT = """\
You are an expert quiz creator for educational content.

Study the material below and generate exactly 5 multiple-choice questions (MCQs).

Output format — use EXACTLY this structure for every question:

Q<n>: <question text>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <letter>
Explanation: <one sentence explanation of why the answer is correct>

Rules:
- Number questions Q1 through Q5.
- All 4 options must be plausible.
- Only one option is correct.
- The correct answer must be clearly supported by the material.
- Do NOT add any preamble or commentary outside the question blocks.

------------------------------------------------
STUDY MATERIAL:
{text}
------------------------------------------------

Begin generating MCQs now:
"""

# ---------------------------------------------------------------------------
# Study Notes Prompt
# ---------------------------------------------------------------------------
# Accepts one placeholder: {text}
# ---------------------------------------------------------------------------

NOTES_PROMPT = """\
You are an expert study note writer.

Read the study material and create SHORT revision notes.

Use EXACTLY these headings.

## Key Concepts
Write ONLY 5 bullet points.

## Important Formulas & Rules
List formulas or rules only.
If none exist, write:
None applicable.

## Quick Revision Bullets
Write EXACTLY 5 short revision bullets.

## Common Misconceptions
Write ONLY 2 common misconceptions.
If none exist, write:
None identified.

Rules:

- Maximum 200 words total.
- Do NOT repeat sentences from the study material.
- Do NOT invent new examples.
- Do NOT create additional study materials.
- Do NOT continue writing after the four sections.
- Return Markdown only.


------------------------------------------------
STUDY MATERIAL:
{text}
------------------------------------------------
"""

# ---------------------------------------------------------------------------
# Definitions Prompt
# ---------------------------------------------------------------------------
# Accepts one placeholder: {text}
# Returns a Markdown table of terms and definitions.
# ---------------------------------------------------------------------------

DEFINITIONS_PROMPT = """\
You are an educational glossary generator.

Read the study material and extract ONLY the most important terms.

Return EXACTLY ONE Markdown table.

| Term | Definition |
|------|------------|

Rules:

- Extract ONLY the 5 most important terms.
- Definitions must use ONLY information found in the study material.
- Each definition must be ONE short sentence.
- Do NOT repeat terms.
- Do NOT generate multiple tables.
- Do NOT add explanations before or after the table.
- Stop immediately after the fifth row.

------------------------------------------------
STUDY MATERIAL:
{text}
------------------------------------------------
"""
