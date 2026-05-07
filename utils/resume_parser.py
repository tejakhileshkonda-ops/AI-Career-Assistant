"""
utils/resume_parser.py
Extracts text, skills, education, and experience from PDF/DOCX resumes.
"""

import io
import re
from typing import IO

# ── Optional heavy imports ────────────────────────────────────────────────────
try:
    import pdfplumber
    PDF_OK = True
except ImportError:
    PDF_OK = False

try:
    import docx
    DOCX_OK = True
except ImportError:
    DOCX_OK = False

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_OK = True
except Exception:
    SPACY_OK = False

# ── Skill keyword bank ────────────────────────────────────────────────────────
SKILL_KEYWORDS = [
    # Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "r", "go", "rust", "kotlin", "swift",
    "sql", "bash", "scala", "matlab", "html", "css",
    # ML / AI
    "machine learning", "deep learning", "nlp", "natural language processing", "computer vision",
    "tensorflow", "pytorch", "keras", "scikit-learn", "xgboost", "lightgbm", "hugging face",
    "transformers", "bert", "gpt", "llm", "langchain", "openai",
    # Data
    "pandas", "numpy", "matplotlib", "seaborn", "plotly", "tableau", "power bi",
    "spark", "hadoop", "kafka", "airflow", "dbt",
    # Cloud / DevOps
    "aws", "gcp", "azure", "docker", "kubernetes", "mlflow", "wandb", "ci/cd",
    "terraform", "ansible", "jenkins", "github actions",
    # Web / Backend
    "react", "angular", "vue", "node.js", "fastapi", "flask", "django", "rest api",
    "graphql", "mongodb", "postgresql", "mysql", "redis",
    # Soft
    "communication", "leadership", "teamwork", "problem solving", "agile", "scrum",
]

EDUCATION_KEYWORDS = [
    "b.tech", "b.e", "b.sc", "m.tech", "m.sc", "mba", "phd", "bachelor", "master",
    "university", "college", "institute", "school", "degree", "diploma", "graduation",
    "cgpa", "gpa", "percentage",
]

EXPERIENCE_KEYWORDS = [
    "experience", "internship", "intern", "worked", "developed", "built", "designed",
    "managed", "led", "implemented", "deployed", "engineer", "analyst", "developer",
    "consultant", "researcher", "assistant",
]


# ─────────────────────────────────────────────────────────────────────────────

def extract_text_from_pdf(file: IO[bytes]) -> str:
    """Extract raw text from a PDF file object."""
    if not PDF_OK:
        return "[pdfplumber not installed – run: pip install pdfplumber]"
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()


def extract_text_from_docx(file: IO[bytes]) -> str:
    """Extract raw text from a DOCX file object."""
    if not DOCX_OK:
        return "[python-docx not installed – run: pip install python-docx]"
    doc = docx.Document(file)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def extract_skills(text: str) -> list[str]:
    """Return a deduplicated list of skills found in the text."""
    text_lower = text.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        if skill in text_lower:
            found.append(skill.title())
    return list(dict.fromkeys(found))  # preserve order, remove duplicates


def extract_education(text: str) -> str:
    """Return lines that likely describe education."""
    lines = text.split("\n")
    edu_lines = [
        line.strip()
        for line in lines
        if any(kw in line.lower() for kw in EDUCATION_KEYWORDS)
    ]
    return "\n".join(edu_lines[:5]) if edu_lines else "Not detected"


def extract_experience(text: str) -> str:
    """Return lines that likely describe work experience."""
    lines = text.split("\n")
    exp_lines = [
        line.strip()
        for line in lines
        if any(kw in line.lower() for kw in EXPERIENCE_KEYWORDS)
    ]
    return "\n".join(exp_lines[:5]) if exp_lines else "Not detected"


def extract_email(text: str) -> str:
    match = re.search(r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}", text)
    return match.group() if match else "Not found"


def extract_phone(text: str) -> str:
    match = re.search(r"(\+?\d[\d\s\-().]{8,}\d)", text)
    return match.group().strip() if match else "Not found"


# ─────────────────────────────────────────────────────────────────────────────

def parse_resume(uploaded_file) -> dict:
    """
    Main entry point.  Accepts a Streamlit UploadedFile and returns a dict:
        {
            "text": str,
            "skills": list[str],
            "education": str,
            "experience": str,
            "email": str,
            "phone": str,
        }
    """
    file_bytes = io.BytesIO(uploaded_file.read())
    name = uploaded_file.name.lower()

    if name.endswith(".pdf"):
        text = extract_text_from_pdf(file_bytes)
    elif name.endswith(".docx"):
        text = extract_text_from_docx(file_bytes)
    else:
        text = "[Unsupported file format. Please upload PDF or DOCX.]"

    return {
        "text": text,
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
    }
