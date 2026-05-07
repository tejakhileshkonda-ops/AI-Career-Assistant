"""
utils/interview_generator.py
Generates personalized interview questions using the LLM API (OpenAI or Gemini).
Falls back to a curated question bank when no API key is present.
"""

import os
import json
import random
from typing import Optional

# ── Optional imports ──────────────────────────────────────────────────────────
try:
    import openai
    OPENAI_OK = True
except ImportError:
    OPENAI_OK = False

# ─────────────────────────────────────────────────────────────────────────────
# Fallback question bank
# ─────────────────────────────────────────────────────────────────────────────

TECH_QUESTIONS = {
    "python": [
        {"question": "Explain the difference between a list and a tuple in Python.",
         "hint": "Focus on mutability and use-cases."},
        {"question": "What are Python decorators and how do you use them?",
         "hint": "Think: @wraps, logging, timing."},
        {"question": "Explain GIL (Global Interpreter Lock) in Python.",
         "hint": "Relate to threading vs multiprocessing."},
    ],
    "machine learning": [
        {"question": "Explain overfitting and how you prevent it.",
         "hint": "Mention regularization, dropout, cross-validation."},
        {"question": "What is the difference between bagging and boosting?",
         "hint": "Compare Random Forest vs XGBoost/AdaBoost."},
        {"question": "How does gradient descent work?",
         "hint": "Discuss learning rate, local minima, variants (SGD, Adam)."},
    ],
    "deep learning": [
        {"question": "Explain the vanishing gradient problem and its solutions.",
         "hint": "ReLU, batch norm, residual connections."},
        {"question": "What is the difference between CNN and RNN?",
         "hint": "Spatial vs sequential data processing."},
        {"question": "Explain attention mechanism in Transformers.",
         "hint": "Q, K, V matrices; self-attention."},
    ],
    "sql": [
        {"question": "What is the difference between INNER JOIN and LEFT JOIN?",
         "hint": "Draw a Venn diagram in your head."},
        {"question": "Explain window functions with an example.",
         "hint": "ROW_NUMBER(), RANK(), LAG(), LEAD()."},
    ],
    "default": [
        {"question": "Describe a challenging technical problem you solved.",
         "hint": "Use the STAR method: Situation, Task, Action, Result."},
        {"question": "How do you stay updated with the latest trends in your field?",
         "hint": "Mention specific blogs, papers, communities."},
        {"question": "Explain a project where you used data to drive a decision.",
         "hint": "Focus on the business impact."},
    ],
}

HR_QUESTIONS = [
    {"question": "Tell me about yourself.",
     "hint": "Keep it under 2 minutes. Past → Present → Future structure."},
    {"question": "What are your greatest strengths?",
     "hint": "Pick strengths relevant to the role and back them with examples."},
    {"question": "Where do you see yourself in 5 years?",
     "hint": "Align your goals with the company's growth."},
    {"question": "Why do you want to work at our company?",
     "hint": "Research the company's mission, products, and recent news."},
    {"question": "Describe a situation where you worked under pressure.",
     "hint": "Use STAR method with quantifiable outcomes."},
    {"question": "How do you handle failure?",
     "hint": "Show growth mindset; focus on what you learned."},
    {"question": "What motivates you?",
     "hint": "Be genuine; tie it to the role's responsibilities."},
    {"question": "Describe a time you had a conflict with a teammate.",
     "hint": "Show empathy, communication, and resolution skills."},
]

DSA_QUESTIONS = [
    {"question": "Explain the time complexity of common sorting algorithms.",
     "hint": "QuickSort O(n log n) avg, MergeSort O(n log n) worst."},
    {"question": "What is a binary search tree? How do you balance it?",
     "hint": "AVL trees, Red-Black trees."},
    {"question": "Explain dynamic programming with an example.",
     "hint": "Fibonacci, Knapsack, Longest Common Subsequence."},
    {"question": "How does a hash map work internally?",
     "hint": "Hash function, collision resolution (chaining, open addressing)."},
    {"question": "What is the difference between DFS and BFS?",
     "hint": "Stack vs Queue; use cases: shortest path (BFS), cycle detection (DFS)."},
]


# ─────────────────────────────────────────────────────────────────────────────

def _fallback_questions(role: str, skills: list, q_types: list) -> dict:
    """Return questions from the built-in bank."""
    result = {}

    if "Technical" in q_types:
        tech_qs = list(TECH_QUESTIONS["default"])
        skills_lower = [s.lower() for s in skills]
        for key, qs in TECH_QUESTIONS.items():
            if any(key in s for s in skills_lower):
                tech_qs = qs + tech_qs
        result["Technical"] = random.sample(tech_qs, min(5, len(tech_qs)))

    if "HR/Behavioral" in q_types:
        result["HR/Behavioral"] = random.sample(HR_QUESTIONS, min(5, len(HR_QUESTIONS)))

    if "DSA/Coding" in q_types:
        result["DSA/Coding"] = random.sample(DSA_QUESTIONS, min(4, len(DSA_QUESTIONS)))

    return result


def _llm_questions(role: str, skills: list, experience: str, q_types: list) -> Optional[dict]:
    """Call OpenAI API to generate personalized questions."""
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key or not OPENAI_OK:
        return None

    try:
        client = openai.OpenAI(api_key=api_key)
        skills_str = ", ".join(skills[:10]) if skills else "general software engineering"
        types_str = ", ".join(q_types)

        prompt = f"""
You are an expert technical interviewer. Generate interview questions for:
- Role: {role}
- Experience: {experience}
- Key skills from resume: {skills_str}
- Question types needed: {types_str}

Return a JSON object with keys matching the question types.
Each key maps to a list of 5 objects with "question" and "hint" fields.
Return ONLY the JSON, no markdown fences.

Example:
{{
  "Technical": [
    {{"question": "...", "hint": "..."}},
    ...
  ],
  "HR/Behavioral": [...]
}}
"""
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1500,
        )
        raw = response.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception as e:
        print(f"LLM question generation failed: {e}")
        return None


# ─────────────────────────────────────────────────────────────────────────────

def generate_interview_questions(
    role: str,
    skills: list,
    experience: str,
    q_types: list,
) -> dict:
    """
    Public API.  Returns a dict like:
        {
            "Technical": [{"question": str, "hint": str}, ...],
            "HR/Behavioral": [...],
            "DSA/Coding": [...],
        }
    """
    llm_result = _llm_questions(role, skills, experience, q_types)
    if llm_result:
        return llm_result
    return _fallback_questions(role, skills, q_types)
