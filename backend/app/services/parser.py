import io
import re
import pdfplumber # type: ignore
from docx import Document # type: ignore

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF file's bytes."""
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract all text from a DOCX file's bytes."""
    doc = Document(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)

def detect_multi_column_layout(file_bytes: bytes) -> bool:
    """
    Detect multi-column layout by checking if words cluster into
    two distinct horizontal zones on the page (a strong ATS red flag).
    """
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            page = pdf.pages[0]
            words = page.extract_words()
            if len(words) < 20:
                return False
            page_width = page.width
            left_count = sum(1 for w in words if w["x0"] < page_width * 0.45)
            right_count = sum(1 for w in words if w["x0"] > page_width * 0.55)
            total = len(words)
            return (left_count / total > 0.25) and (right_count / total > 0.25)
    except Exception:
        return False

def detect_tables(file_bytes: bytes) -> bool:
    """Tables often break ATS parsing - flag if any are found."""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                if page.find_tables():
                    return True
        return False
    except Exception:
        return False


def detect_tiny_fonts(file_bytes: bytes) -> bool:
    """Fonts below ~9pt are hard for ATS/recruiters to parse reliably."""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            page = pdf.pages[0]
            chars = page.chars
            if len(chars) < 20:
                return False
            sizes = [c["size"] for c in chars]
            sizes.sort()
            median_size = sizes[len(sizes) // 2]
            return median_size < 9
    except Exception:
        return False


def contact_info_near_top(text: str) -> bool:
    """Contact info should appear early - ATS often only scans the top portion."""
    top_portion = text[:400]
    has_email_top = bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", top_portion))
    has_phone_top = bool(re.search(r"(\+?\d{1,3}[-.\s]?)?\d{10}", top_portion))
    return has_email_top or has_phone_top

def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    """
    Dispatch to the right extractor based on file extension,
    after verifying the file's real content matches its claimed type.
    """
    lower_name = filename.lower()
    real_type = detect_real_file_type(file_bytes)

    if lower_name.endswith(".pdf"):
        if real_type != "pdf":
            raise ValueError(
                "This file is named as a PDF but its content doesn't match a real PDF. "
                "It may be corrupted or mislabeled."
            )
        text = extract_text_from_pdf(file_bytes)

    elif lower_name.endswith(".docx"):
        if real_type != "docx":
            raise ValueError(
                "This file is named as a DOCX but its content doesn't match a real Word file. "
                "It may be corrupted or mislabeled."
            )
        text = extract_text_from_docx(file_bytes)

    else:
        raise ValueError("Unsupported file type. Please upload a .pdf or .docx file.")

    if not text.strip():
        raise ValueError(
            "Could not extract any text from this file. "
            "It may be a scanned image or corrupted."
        )

    layout_flags = {"multi_column": False, "has_tables": False, "tiny_fonts": False}
    if lower_name.endswith(".pdf"):
        layout_flags["multi_column"] = detect_multi_column_layout(file_bytes)
        layout_flags["has_tables"] = detect_tables(file_bytes)
        layout_flags["tiny_fonts"] = detect_tiny_fonts(file_bytes)
    layout_flags["contact_near_top"] = contact_info_near_top(text)

    return text, layout_flags

def detect_real_file_type(file_bytes: bytes) -> str:
    """
    Inspect the file's actual bytes (not its name) to determine its real type.
    Returns "pdf", "docx", or "unknown".
    """
    if file_bytes[:4] == b"%PDF":
        return "pdf"
    elif file_bytes[:2] == b"PK":
        return "docx"
    else:
        return "unknown"