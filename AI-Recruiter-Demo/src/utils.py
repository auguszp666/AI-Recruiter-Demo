import re
import pdfplumber


def load_pdf_text(pdf_path):
    """Load text content from PDF."""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text


def clean_text(text):
    """Simple text cleaning for resume/policy content."""
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text
