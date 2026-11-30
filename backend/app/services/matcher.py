from sentence_transformers import SentenceTransformer, util

# Load once at import time — reused across all requests instead of reloading per call
model = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_match_score(resume_text: str, jd_text: str) -> dict:
    """
    Compute semantic similarity between resume and job description.
    Returns a 0-100 match score.
    """
    resume_embedding = model.encode(resume_text, convert_to_tensor=True)
    jd_embedding = model.encode(jd_text, convert_to_tensor=True)

    similarity = util.cos_sim(resume_embedding, jd_embedding).item()

    match_score = round(similarity * 100, 1)
    match_score = max(0, min(100, match_score))

    return {"match_score": match_score}