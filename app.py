import streamlit as st
import os
from utils.resume_parser import parse_resume
from utils.ats_score import calculate_ats_score
from utils.interview_generator import generate_interview_questions
from utils.chatbot import career_chatbot

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Career Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: #f8f9ff;
        border: 1px solid #e0e4ff;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }
    .score-badge {
        background: linear-gradient(135deg, #11998e, #38ef7d);
        color: white;
        padding: 0.5rem 1.5rem;
        border-radius: 50px;
        font-size: 1.5rem;
        font-weight: bold;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
    }
    .stButton > button:hover {
        opacity: 0.9;
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🚀 AI Career Assistant</h1>
    <p style="font-size:1.1rem; opacity:0.9;">
        Resume Analyzer · ATS Scorer · Interview Prep · Career Guidance
    </p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar Navigation ────────────────────────────────────────────────────────
with st.sidebar:
    st.image("assets/logo.png", use_column_width=True) if os.path.exists("assets/logo.png") else None
    st.title("Navigation")
    page = st.radio(
        "Go to",
        ["🏠 Home", "📄 Resume Analyzer", "🎯 ATS Score Checker",
         "❓ Interview Questions", "💬 Career Chatbot", "📚 Skill Recommender"],
    )
    st.markdown("---")
    st.markdown("**API Settings**")
    api_key = st.text_input("OpenAI / Gemini API Key", type="password",
                             help="Paste your API key here. It is never stored.")
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
        st.success("API key set ✓")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: HOME
# ─────────────────────────────────────────────────────────────────────────────
if page == "🏠 Home":
    col1, col2, col3 = st.columns(3)
    features = [
        ("📄", "Resume Analyzer", "Extract skills, education & experience automatically"),
        ("🎯", "ATS Score Checker", "Match your resume against any job description"),
        ("❓", "Interview Questions", "AI-generated technical & HR questions"),
        ("💬", "Career Chatbot", "Get personalized career roadmap guidance"),
        ("📚", "Skill Recommender", "Discover missing skills & top learning resources"),
        ("🚀", "One-Click Deploy", "Deploy on Streamlit Cloud, Render or HF Spaces"),
    ]
    for i, (icon, title, desc) in enumerate(features):
        col = [col1, col2, col3][i % 3]
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <h3>{icon} {title}</h3>
                <p style="color:#555">{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("### 📌 How It Works")
    steps = ["Upload your Resume (PDF/DOCX)",
             "AI extracts text, skills & education",
             "Get ATS score vs job description",
             "Receive tailored interview questions",
             "Chat with AI for career guidance",
             "See recommended skills & courses"]
    for i, s in enumerate(steps, 1):
        st.markdown(f"**Step {i}:** {s}")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: RESUME ANALYZER
# ─────────────────────────────────────────────────────────────────────────────
elif page == "📄 Resume Analyzer":
    st.header("📄 Resume Analyzer")
    uploaded = st.file_uploader("Upload Resume (PDF or DOCX)", type=["pdf", "docx"])

    if uploaded:
        with st.spinner("Parsing resume..."):
            result = parse_resume(uploaded)

        st.success("Resume parsed successfully!")

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📋 Extracted Text Preview")
            st.text_area("", result["text"][:1500] + "...", height=250)

        with col2:
            st.subheader("🛠️ Identified Skills")
            if result["skills"]:
                for skill in result["skills"]:
                    st.badge(skill) if hasattr(st, "badge") else st.markdown(f"`{skill}`")
            else:
                st.info("No skills detected. Add more technical keywords to your resume.")

            st.subheader("🎓 Education")
            st.write(result.get("education", "Not detected"))

            st.subheader("💼 Experience")
            st.write(result.get("experience", "Not detected"))

        # Store for later pages
        st.session_state["resume_text"] = result["text"]
        st.session_state["skills"] = result["skills"]

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: ATS SCORE CHECKER
# ─────────────────────────────────────────────────────────────────────────────
elif page == "🎯 ATS Score Checker":
    st.header("🎯 ATS Score Checker")

    resume_text = st.session_state.get("resume_text", "")
    if not resume_text:
        st.warning("Please upload your resume first in the Resume Analyzer tab.")
        resume_text = st.text_area("Or paste your resume text here:", height=200)

    job_desc = st.text_area("Paste Job Description:", height=200,
                             placeholder="Paste the full job description here...")

    if st.button("Calculate ATS Score") and job_desc:
        with st.spinner("Analyzing compatibility..."):
            score_data = calculate_ats_score(resume_text, job_desc)

        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown(f"""
            <div style="text-align:center; padding:2rem;">
                <div class="score-badge">{score_data['score']}%</div>
                <p style="margin-top:1rem; font-size:1.1rem;">ATS Match Score</p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.subheader("✅ Matched Keywords")
            st.write(", ".join(score_data["matched"]) or "None found")

            st.subheader("❌ Missing Keywords")
            st.write(", ".join(score_data["missing"]) or "Great! No critical keywords missing")

            st.subheader("💡 Suggestions")
            for tip in score_data["suggestions"]:
                st.markdown(f"• {tip}")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: INTERVIEW QUESTIONS
# ─────────────────────────────────────────────────────────────────────────────
elif page == "❓ Interview Questions":
    st.header("❓ AI Interview Question Generator")

    skills = st.session_state.get("skills", [])
    role = st.text_input("Target Job Role:", placeholder="e.g. Data Scientist, ML Engineer")
    experience = st.selectbox("Experience Level:", ["Fresher (0-1 yr)", "Junior (1-3 yr)",
                                                    "Mid (3-5 yr)", "Senior (5+ yr)"])
    q_type = st.multiselect("Question Types:", ["Technical", "HR/Behavioral", "DSA/Coding"],
                             default=["Technical", "HR/Behavioral"])

    if st.button("Generate Questions") and role:
        with st.spinner("Generating personalized questions..."):
            questions = generate_interview_questions(role, skills, experience, q_type)

        for qtype, qs in questions.items():
            st.subheader(f"📌 {qtype} Questions")
            for i, q in enumerate(qs, 1):
                with st.expander(f"Q{i}. {q['question']}"):
                    st.markdown(f"**💡 Hint:** {q.get('hint', 'Think carefully!')}")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: CAREER CHATBOT
# ─────────────────────────────────────────────────────────────────────────────
elif page == "💬 Career Chatbot":
    st.header("💬 Career Guidance Chatbot")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content":
             "Hi! 👋 I'm your AI Career Advisor. Ask me anything about career paths, "
             "skills to learn, resume tips, or interview preparation!"}
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if prompt := st.chat_input("Ask a career question..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        context = st.session_state.get("resume_text", "")
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply = career_chatbot(prompt, context, st.session_state.messages)
            st.write(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: SKILL RECOMMENDER
# ─────────────────────────────────────────────────────────────────────────────
elif page == "📚 Skill Recommender":
    st.header("📚 Skill Recommendation System")

    skills = st.session_state.get("skills", [])
    role = st.text_input("Your Target Role:", placeholder="e.g. Data Scientist")

    if skills:
        st.info(f"Skills from your resume: {', '.join(skills)}")

    if st.button("Get Recommendations") and role:
        # Role-based skill maps
        role_skills = {
            "data scientist": ["Python", "Pandas", "NumPy", "Scikit-learn", "TensorFlow",
                               "SQL", "Statistics", "Tableau", "Deep Learning", "NLP"],
            "ml engineer": ["Python", "TensorFlow", "PyTorch", "Docker", "Kubernetes",
                             "MLflow", "FastAPI", "AWS/GCP", "CI/CD", "Spark"],
            "software engineer": ["Data Structures", "Algorithms", "System Design",
                                   "Git", "Docker", "REST APIs", "SQL", "Cloud"],
            "web developer": ["HTML", "CSS", "JavaScript", "React", "Node.js",
                               "MongoDB", "REST APIs", "Git", "TypeScript", "Docker"],
        }

        key = role.lower()
        required = next((v for k, v in role_skills.items() if k in key),
                        ["Python", "Communication", "Problem Solving", "Git"])

        current = [s.lower() for s in skills]
        missing = [s for s in required if s.lower() not in current]
        present = [s for s in required if s.lower() in current]

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("✅ You Already Have")
            for s in present:
                st.markdown(f"✅ {s}")

        with col2:
            st.subheader("🎯 Skills to Learn")
            courses = {
                "Python": "https://www.coursera.org/learn/python",
                "TensorFlow": "https://www.tensorflow.org/learn",
                "Docker": "https://docs.docker.com/get-started/",
                "SQL": "https://www.w3schools.com/sql/",
                "React": "https://react.dev/learn",
            }
            for s in missing:
                link = courses.get(s, f"https://www.google.com/search?q=learn+{s}")
                st.markdown(f"📌 [{s}]({link})")

        completion = int(len(present) / len(required) * 100) if required else 0
        st.subheader(f"📊 Role Readiness: {completion}%")
        st.progress(completion / 100)

# ─────────────────────────────────────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#888'>AI Career Assistant · Built with Python & Streamlit · "
    "<a href='https://github.com/' target='_blank'>GitHub</a></p>",
    unsafe_allow_html=True
)
