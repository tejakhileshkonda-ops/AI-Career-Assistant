"""
utils/ats_score.py
Calculates an ATS compatibility score between a resume and a job description
using TF-IDF + Cosine Similarity, with keyword gap analysis.
"""

import re
import string
from typing import Optional

# ── Optional heavy imports ────────────────────────────────────────────────────
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_OK = True
except ImportError:
    SKLEARN_OK = False

try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    _st_model: Optional[SentenceTransformer] = None  # lazy-loaded
    ST_OK = True
except ImportError:
    ST_OK = False

# ─────────────────────────────────────────────────────────────────────────────

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "can",
    "could", "should", "may", "might", "shall", "must", "that", "this",
    "these", "those", "we", "you", "he", "she", "it", "they", "i",
}


def _clean(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s+#]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _tokenize(text: str) -> set[str]:
    tokens = set(_clean(text).split())
    return tokens - STOPWORDS


def _extract_keywords(text: str, top_n: int = 40) -> list[str]:
    """Return the most meaningful keywords from text using TF-IDF on a single doc."""
    if SKLEARN_OK:
        try:
            vec = TfidfVectorizer(
                ngram_range=(1, 2),
                stop_words="english",
                max_features=top_n,
            )
            vec.fit_transform([text])
            return list(vec.get_feature_names_out())
        except Exception:
            pass
    # Fallback: simple frequency
    tokens = list(_tokenize(text))
    return tokens[:top_n]


def _tfidf_score(resume: str, job: str) -> float:
    if not SKLEARN_OK:
        return _jaccard_score(resume, job)
    try:
        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        tfidf = vec.fit_transform([resume, job])
        score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
        return round(float(score) * 100, 1)
    except Exception:
        return _jaccard_score(resume, job)


def _jaccard_score(resume: str, job: str) -> float:
    r, j = _tokenize(resume), _tokenize(job)
    if not j:
        return 0.0
    return round(len(r & j) / len(r | j) * 100, 1)


def _semantic_score(resume: str, job: str) -> float:
    """Sentence-Transformers cosine similarity (optional)."""
    global _st_model
    if not ST_OK:
        return None
    try:
        if _st_model is None:
            _st_model = SentenceTransformer("all-MiniLM-L6-v2")
        embs = _st_model.encode([resume[:512], job[:512]])
        sim = np.dot(embs[0], embs[1]) / (
            np.linalg.norm(embs[0]) * np.linalg.norm(embs[1]) + 1e-8
        )
        return round(float(sim) * 100, 1)
    except Exception:
        return None


def _generate_suggestions(score: float, missing: list[str]) -> list[str]:
    tips = []
    if score < 40:
        tips.append("Your resume needs significant keyword alignment with this job description.")
    elif score < 65:
        tips.append("Good start! Add more relevant keywords to increase your score.")
    else:
        tips.append("Strong match! Minor tweaks can push you over 80%.")

    if missing:
        tips.append(f"Add these missing keywords naturally: {', '.join(missing[:5])}.")
    tips.append("Use the exact job title from the posting in your resume header or summary.")
    tips.append("Quantify achievements (e.g., 'Improved accuracy by 15%') to stand out.")
    tips.append("Keep formatting simple — avoid tables and columns that confuse ATS parsers.")
    return tips


# ─────────────────────────────────────────────────────────────────────────────

def calculate_ats_score(resume_text: str, job_description: str) -> dict:
    """
    Returns:
        {
            "score": int (0-100),
            "matched": list[str],
            "missing": list[str],
            "suggestions": list[str],
            "method": str,
        }
    """
    if not resume_text.strip() or not job_description.strip():
        return {
            "score": 0,
            "matched": [],
            "missing": [],
            "suggestions": ["Please provide both resume text and a job description."],
            "method": "none",
        }

    # Primary score
    tfidf = _tfidf_score(resume_text, job_description)
    semantic = _semantic_score(resume_text, job_description)

    if semantic is not None:
        final_score = round(0.5 * tfidf + 0.5 * semantic)
        method = "TF-IDF + Semantic Embeddings"
    else:
        final_score = round(tfidf)
        method = "TF-IDF Cosine Similarity"

    final_score = max(0, min(100, final_score))

    # Keyword gap analysis
    jd_keywords = set(_extract_keywords(job_description, top_n=30))
    resume_tokens = _tokenize(resume_text)

    matched = sorted([kw for kw in jd_keywords if any(w in resume_tokens for w in kw.split())])
    missing = sorted([kw for kw in jd_keywords if not any(w in resume_tokens for w in kw.split())])

    return {
        "score": final_score,
        "matched": matched[:20],
        "missing": missing[:20],
        "suggestions": _generate_suggestions(final_score, missing),
        "method": method,
    }
