# ResumeIQ — AI-Powered Resume Screener

An AI-powered web app that analyzes resumes against job descriptions — checking ATS compatibility, calculating job match scores, identifying missing skills, and generating likely interview questions.

## Features

- **ATS Friendliness Check** — scores resumes against common applicant tracking system requirements: contact info, section headings, word count, multi-column layouts, tables, tiny fonts, and contact info placement
- **Job Description Match Score** — semantic similarity between resume and JD using sentence embeddings
- **Missing Skills Detection** — identifies skills mentioned in the JD but absent from the resume, with curated course recommendations
- **Keyword Coverage** — full checklist of every JD skill, marked found/missing, with an overall coverage percentage
- **Interview Question Generator** — generates realistic technical interview questions based on the resume and job description
- **Live Resume Preview** — see your uploaded PDF alongside the analysis tools

## Tech Stack

**Backend**
- FastAPI (Python)
- pdfplumber / python-docx — resume text extraction with magic-byte file validation
- sentence-transformers (`all-MiniLM-L6-v2`) — semantic JD matching via cosine similarity
- Groq API (Llama 3.3 70B) — missing skills, keyword coverage, and interview question generation

**Frontend**
- HTML / CSS / JavaScript (vanilla, no framework)
- Served directly by FastAPI via `StaticFiles`

**No database** — the app is stateless by design; each analysis is processed fresh and not persisted.

## Project Structure

\`\`\`
resume-screener/
  backend/
    app/
      main.py                    # FastAPI app, single /upload-resume endpoint
      services/
        parser.py                # PDF/DOCX text extraction, layout detection
        ats_checker.py           # ATS scoring logic
        matcher.py                # JD-resume semantic match
        llm_service.py             # Groq API calls for skills/questions
        course_recommender.py       # Skill-to-course lookup table
    requirements.txt
  frontend/
    index.html
    style.css
    script.js
\`\`\`

## Setup

### 1. Clone and set up the backend

\`\`\`bash
cd backend
python -m venv venv
venv\\Scripts\\activate        # Windows
pip install -r requirements.txt
\`\`\`

### 2. Add your Groq API key

Create a `.env` file inside `backend/`:

\`\`\`
GROQ_API_KEY=your_key_here
\`\`\`

Get a free key at [console.groq.com](https://console.groq.com) — no billing required.

### 3. Run the app

\`\`\`bash
uvicorn app.main:app --reload
\`\`\`

Visit `http://127.0.0.1:8000` — the FastAPI backend serves the frontend directly.

## How It Works

1. User uploads a resume (PDF/DOCX) — file type is verified via magic bytes, not just extension
2. Text is extracted along with layout metadata (multi-column detection, table detection, font size analysis)
3. User selects which checks to run and optionally pastes a job description
4. Backend runs rule-based ATS scoring, embedding-based JD matching, and an LLM call for skills/questions in parallel logic paths
5. Results are returned as structured JSON and rendered client-side

## Known Limitations

- Only `.pdf` and `.docx` are supported (no legacy `.doc`)
- Course recommendations are limited to a curated list of common skills
- No persistent history — results are not saved between sessions
- Free-tier LLM API has a token limit per request; very long resumes/JDs are truncated

## Possible Future Additions

- Resume rewrite assistant (LLM-suggested improvements without inventing experience)
- Persistent history with a database
- Support for additional file formats