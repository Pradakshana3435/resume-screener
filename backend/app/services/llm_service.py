import os
import json
from dotenv import load_dotenv # type: ignore
from groq import Groq # type: ignore

# Load variables from .env into the environment
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)


def analyze_resume_with_llm(resume_text: str, jd_text: str) -> dict:
    """
    Sends resume + JD to Groq (Llama model) and asks for:
    - missing skills (present in JD but not resume)
    - possible technical interview questions based on both

    Returns a Python dict parsed from the model's JSON response.
    Always returns a dict, even on failure.
    """
    MAX_CHARS = 6000
    resume_text = resume_text[:MAX_CHARS]
    jd_text = jd_text[:MAX_CHARS]
    
    fallback_result = {
        "missing_skills": [],
        "interview_questions": [],
        "error": "Could not get a response from the AI service. Please try again."
    }

    prompt = f"""
You are an expert technical recruiter and resume analyst.

Compare the RESUME and JOB DESCRIPTION below. Respond with ONLY valid JSON,
no markdown formatting, no backticks, no extra commentary. Use this exact structure:

{{
  "missing_skills": ["skill1", "skill2"],
  "keyword_coverage": [
    {{"skill": "Python", "found": true}},
    {{"skill": "Docker", "found": false}}
  ],
  "interview_questions": ["question1", "question2", "question3"]
}}

Rules:
- missing_skills: list specific skills/technologies mentioned in the JOB DESCRIPTION
  that are NOT present anywhere in the RESUME. Before including a skill, carefully
  re-check the ENTIRE resume text (including any "Skills", "Technical Skills", or
  similar sections) to confirm it is genuinely absent. Do NOT list a skill if it
  appears anywhere in the resume, even if phrased slightly differently
  (e.g. "PowerBI" vs "Power BI" should count as the same skill).
  Keep each skill name short (1-4 words).
- interview_questions: generate 5 realistic technical interview questions based on
  BOTH the resume's actual projects/skills AND the job description's requirements.
- keyword_coverage: list EVERY skill/technology explicitly mentioned in the JOB
  DESCRIPTION (both ones present and absent in the resume), marking "found": true
  if it appears anywhere in the resume, "found": false otherwise. This should
  cover the same skills already reflected in missing_skills, plus the ones that
  WERE found. Keep each skill name short (1-4 words).
RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        raw_text = response.choices[0].message.content.strip()

        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            raw_text = raw_text.replace("json", "", 1).strip()

        result = json.loads(raw_text)
        return result

    except Exception as e:
        print(f"---LLM CALL FAILED: {type(e).__name__}: {e}---")
        return fallback_result