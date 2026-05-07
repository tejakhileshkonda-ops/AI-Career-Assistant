"""
utils/chatbot.py
Career Guidance Chatbot backed by OpenAI GPT or a rule-based fallback.
"""

import os
import random
from typing import Optional

try:
    import openai
    OPENAI_OK = True
except ImportError:
    OPENAI_OK = False

# ─────────────────────────────────────────────────────────────────────────────
# Rule-based fallback responses
# ─────────────────────────────────────────────────────────────────────────────

ROADMAPS = {
    "data scientist": """
📊 **Data Scientist Roadmap:**
1. **Python & Statistics** – NumPy, Pandas, probability, hypothesis testing
2. **Data Visualization** – Matplotlib, Seaborn, Plotly, Tableau
3. **Machine Learning** – Scikit-learn, regression, classification, clustering
4. **Deep Learning** – TensorFlow/PyTorch, CNNs, RNNs, Transformers
5. **NLP** – NLTK, SpaCy, Hugging Face, LLMs
6. **SQL & Databases** – PostgreSQL, MongoDB
7. **Cloud & MLOps** – AWS/GCP, Docker, MLflow, Airflow
8. **Portfolio** – Kaggle competitions, GitHub projects, blog posts
""",
    "ml engineer": """
⚙️ **ML Engineer Roadmap:**
1. **Python & Math** – Linear algebra, calculus, statistics
2. **ML Algorithms** – Supervised/unsupervised, optimization
3. **Deep Learning** – PyTorch, model architecture design
4. **MLOps** – MLflow, Kubeflow, model serving (FastAPI, TorchServe)
5. **Cloud** – AWS SageMaker / GCP Vertex AI / Azure ML
6. **DevOps** – Docker, Kubernetes, CI/CD pipelines
7. **LLM Engineering** – LangChain, vector databases, fine-tuning
""",
    "software engineer": """
💻 **Software Engineer Roadmap:**
1. **DSA** – Arrays, Trees, Graphs, DP – practice on LeetCode
2. **Languages** – Python/Java/C++ + one scripting language
3. **System Design** – Load balancing, caching, databases, microservices
4. **Backend** – REST APIs, FastAPI/Django/Spring Boot
5. **Frontend** – React or Vue basics
6. **DevOps** – Docker, Git, CI/CD, Linux
7. **Cloud** – AWS/GCP fundamentals
""",
    "web developer": """
🌐 **Web Developer Roadmap:**
1. **HTML/CSS** – Flexbox, Grid, responsive design
2. **JavaScript** – ES6+, async/await, DOM manipulation
3. **React** – Hooks, state management (Redux/Zustand)
4. **Backend** – Node.js + Express or Python + FastAPI
5. **Databases** – PostgreSQL + MongoDB
6. **DevOps** – Docker, Vercel/Netlify deployment, GitHub Actions
7. **TypeScript** – Type safety for production apps
""",
}

QUICK_ANSWERS = {
    "resume": "Keep your resume to 1 page (for <5 years exp). Use bullet points starting with action verbs. Quantify results (e.g., 'Reduced latency by 30%'). Tailor it for each job.",
    "interview": "Research the company, practice STAR stories, revise DSA basics, prepare 5 questions to ask the interviewer, and do mock interviews with a friend or mirror.",
    "salary": "Research on Glassdoor, LinkedIn Salary, and Levels.fyi. Ask for 10-15% above your minimum. Never reveal your current salary first.",
    "switch": "Update LinkedIn, build a portfolio project in your target domain, network on LinkedIn, apply to 5-10 jobs/day, and use referrals whenever possible.",
    "internship": "Apply early (3-6 months before start). Focus on GitHub projects, Kaggle rankings, and open-source contributions. Cold-email alumni on LinkedIn.",
    "linkedin": "Complete all sections, get 500+ connections, post about projects, get skills endorsed, request recommendations from professors and colleagues.",
    "skill": "Focus on in-demand skills for your target role: Python, SQL, Machine Learning for Data roles; React, Node.js for Web; System Design for SWE.",
    "freelance": "Start on Upwork or Toptal. Build a niche portfolio. Charge market rate. Deliver on time and collect reviews. Scale through referrals.",
    "college": "Focus on DSA, projects, internships, and competitive programming. Maintain CGPA above 7.5 for on-campus placements. Network at hackathons.",
    "higher studies": "For MS: GRE/TOEFL, 3+ strong LORs, SOP, research experience. For MBA: GMAT, work experience, leadership stories, essays.",
}


def _rule_based_reply(user_message: str) -> str:
    msg = user_message.lower()

    # Roadmap requests
    for role, roadmap in ROADMAPS.items():
        if role in msg or role.replace(" ", "") in msg.replace(" ", ""):
            return f"Here's a roadmap for **{role.title()}**:\n{roadmap}"

    # Quick answers
    for keyword, answer in QUICK_ANSWERS.items():
        if keyword in msg:
            return f"💡 **{keyword.title()} Advice:**\n\n{answer}"

    # Generic helpful responses
    generic = [
        "Great question! To give you the best advice, could you tell me your current role, target role, and years of experience?",
        "Career growth is about consistent learning + networking + execution. Which area do you want to focus on today?",
        "I recommend: (1) Build 2-3 strong portfolio projects, (2) Contribute to open-source, (3) Network actively on LinkedIn. Which would you like to explore?",
        "Learning resources I love: Coursera, fast.ai, Hugging Face docs, LeetCode, and Andrej Karpathy's YouTube channel. What topic are you exploring?",
    ]
    return random.choice(generic)


def _openai_reply(user_message: str, resume_context: str, history: list) -> Optional[str]:
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key or not OPENAI_OK:
        return None

    try:
        client = openai.OpenAI(api_key=api_key)

        system_prompt = """You are an expert AI Career Advisor with deep knowledge of:
- Tech industry hiring (ML, Data Science, SWE, Web Dev)
- Resume writing and ATS optimization
- Interview preparation (DSA, System Design, Behavioral)
- Career switching and growth strategies
- Learning roadmaps and skill development

Be concise, actionable, and encouraging. Use bullet points for lists.
Keep responses under 300 words unless the user asks for a detailed breakdown."""

        if resume_context:
            system_prompt += f"\n\nUser's resume context:\n{resume_context[:800]}"

        messages = [{"role": "system", "content": system_prompt}]

        # Include last 6 messages for context
        for msg in history[-6:]:
            messages.append({"role": msg["role"], "content": msg["content"]})

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.7,
            max_tokens=400,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"OpenAI chatbot error: {e}")
        return None


# ─────────────────────────────────────────────────────────────────────────────

def career_chatbot(user_message: str, resume_context: str, history: list) -> str:
    """
    Public API.
    Tries OpenAI first; falls back to rule-based responses.
    """
    llm_reply = _openai_reply(user_message, resume_context, history)
    if llm_reply:
        return llm_reply
    return _rule_based_reply(user_message)
