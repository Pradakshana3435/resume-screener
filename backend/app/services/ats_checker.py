import re
def has_email(text: str) -> bool:
    """Check if the resume text contains an email address."""
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    return bool(re.search(pattern, text))

def has_phone_number(text: str) -> bool:
    """Check if the resume text contains a phone number."""
    pattern = r"(\+?\d{1,3}[-.\s]?)?\d{10}"
    return bool(re.search(pattern, text))

def is_letter_spaced_line(line: str) -> bool:
    """
    Detect decorative heading lines like 'E D U C A T I O N' -
    mostly single letters separated by spaces.
    """
    tokens = line.split()
    if len(tokens) < 3:
        return False
    single_letter_tokens = [t for t in tokens if len(t) == 1 and t.isalpha()]
    return len(single_letter_tokens) / len(tokens) > 0.7

def find_missing_sections(text: str) -> list:
    """
    Check for standard resume section headings.
    Handles both normal headings and decorative letter-spaced headings
    (e.g. 'E D U C A T I O N'), including cases where two headings
    got merged onto one line during PDF extraction.
    """
    lines = text.split("\n")

    expected_sections = {
        "experience": ["experience", "work history", "employment", "professional experience", "work experience","internship experience"],
        "education": ["education", "academic background"],
        "skills": ["skills", "technical skills", "core competencies"],
    }

    found_sections = set()

    for line in lines:
        clean_line = line.strip().lower()

        if not clean_line:
            continue

        if len(clean_line.split()) <= 4:
            for section_name, keywords in expected_sections.items():
                for keyword in keywords:
                    if clean_line == keyword or keyword in clean_line:
                        found_sections.add(section_name)

        # Case 2: decorative letter-spaced headings (e.g. "E D U C A T I O N")
        if is_letter_spaced_line(line.strip()):
            despaced_line = clean_line.replace(" ", "")
            for section_name, keywords in expected_sections.items():
                for keyword in keywords:
                    despaced_keyword = keyword.replace(" ", "")
                    if despaced_keyword in despaced_line:
                        found_sections.add(section_name)

    missing = [section for section in expected_sections if section not in found_sections]
    return missing

def check_word_count(text: str) -> dict:
    """
    Check if the resume length is in a reasonable range.
    Too short = likely missing detail. Too long = may overwhelm ATS/recruiters.
    """
    word_count = len(text.split())

    if word_count < 150:
        status = "too_short"
    elif word_count > 1000:
        status = "too_long"
    else:
        status = "good"

    return {"word_count": word_count, "status": status}

def check_layout_complexity(text: str) -> bool:
    """Detect likely multi-column layout via short average line length."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if len(lines) < 10:
        return False
    avg_words = sum(len(l.split()) for l in lines) / len(lines)
    return avg_words < 4.5

def evaluate_ats_friendliness(text: str, layout_flags: dict = None) -> dict:
    if layout_flags is None:
        layout_flags = {}
    """Run all ATS checks and produce an overall score + actionable tips.
    If the document doesn't look like a resume at all, flag that instead
    of returning a misleadingly moderate score.
    """
    email_found = has_email(text)
    phone_found = has_phone_number(text)
    missing_sections = find_missing_sections(text)
    word_count_result = check_word_count(text)
    likely_multi_column = layout_flags.get("multi_column", False)
    major_issues = 0

    if not email_found:
        major_issues += 1

    if not phone_found:
        major_issues += 1

    if len(missing_sections) >= 2:
        major_issues += 1

    if len(missing_sections) == 3:
        major_issues += 2
    if major_issues >= 3:
        return {
            "ats_score": 0,
            "has_email": email_found,
            "has_phone": phone_found,
            "missing_sections": missing_sections,
            "word_count": word_count_result["word_count"],
            "tips": ["This document doesn't appear to be a resume. Please upload a valid resume file."],
            "looks_like_resume": False
        }
    tips = []
    score = 100
    if not email_found:
        tips.append("Add a clearly visible email address.")
        score -= 20

    if not phone_found:
        tips.append("Add a clearly visible phone number.")
        score -= 15

    for section in missing_sections:
        tips.append(f"Add a clear '{section.title()}' section heading.")
        score -= 10

    if word_count_result["status"] == "too_short":
        tips.append("Your resume seems short on content. Consider adding more detail.")
        score -= 15
    elif word_count_result["status"] == "too_long":
        tips.append("Your resume may be too long. Consider trimming to 1-2 pages worth of content.")
        score -= 10

    if likely_multi_column:
        tips.append("This resume may use a multi-column or icon-heavy layout, which many ATS systems struggle to parse correctly. Consider a single-column format.")
        score -= 20

    score = max(score, 0)

    if layout_flags.get("has_tables"):
        tips.append("This resume contains tables, which many ATS systems fail to parse correctly. Consider converting table content to plain text.")
        score -= 15

    if layout_flags.get("tiny_fonts"):
        tips.append("Some text appears to use a very small font size, which can be hard for ATS systems and recruiters to read. Use at least 10-11pt.")
        score -= 10

    if not layout_flags.get("contact_near_top", True):
        tips.append("Your contact information doesn't appear near the top of the resume. Move it to the very top for better ATS visibility.")
        score -= 10

    return {
        "ats_score": score,
        "has_email": email_found,
        "has_phone": phone_found,
        "missing_sections": missing_sections,
        "word_count": word_count_result["word_count"],
        "tips": tips,
        "looks_like_resume": True
    }