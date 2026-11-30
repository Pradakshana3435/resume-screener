from fastapi.staticfiles import StaticFiles # type: ignore
from fastapi import FastAPI, UploadFile, File, Form, HTTPException # type: ignore
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from app.services.parser import extract_resume_text
from app.services.ats_checker import evaluate_ats_friendliness
from app.services.matcher import calculate_match_score
from app.services.llm_service import analyze_resume_with_llm
from app.services.course_recommender import get_course_recommendations

app = FastAPI(title="Resume Screener API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):
    file_bytes = await file.read()

    try:
        extracted_text, layout_flags = extract_resume_text(file.filename, file_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    ats_result = evaluate_ats_friendliness(extracted_text, layout_flags)
    match_result = calculate_match_score(extracted_text, job_description)
    llm_result = analyze_resume_with_llm(extracted_text, job_description)
    course_recommendations = get_course_recommendations(llm_result.get("missing_skills", []))


    return {
        "filename": file.filename,
        "character_count": len(extracted_text),
        "extracted_text": extracted_text,
        "ats_evaluation": ats_result,
        "match_evaluation": match_result,
        "skills_and_questions": llm_result,
        "course_recommendations": course_recommendations
    }
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")