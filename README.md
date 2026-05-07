# 🚀 AI Career Assistant – Resume Analyzer & Interview Preparation System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red?logo=streamlit)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5-green?logo=openai)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Stars](https://img.shields.io/github/stars/yourusername/AI-Career-Assistant?style=social)

**An AI-powered web app that analyzes resumes, calculates ATS scores, generates interview questions, and provides personalized career guidance using NLP, LLMs, and Semantic Similarity.**

[🌐 Live Demo](#) · [📖 Documentation](#features) · [🐛 Report Bug](../../issues) · [✨ Request Feature](../../issues)

</div>

---

## 📸 Screenshots

> Add screenshots of each page after running the app.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 **Resume Analyzer** | Upload PDF/DOCX → auto-extract text, skills, education, experience |
| 🎯 **ATS Score Checker** | TF-IDF + Cosine Similarity score vs job description |
| ❓ **Interview Generator** | AI-generated technical, HR & DSA questions personalized to your resume |
| 💬 **Career Chatbot** | GPT-powered advisor for career paths, roadmaps & salary tips |
| 📚 **Skill Recommender** | Gap analysis with curated learning resources |

---

## 🛠️ Tech Stack

```
Frontend      → Streamlit
Backend       → Python 3.10+
NLP           → spaCy, NLTK
ML            → scikit-learn (TF-IDF, Cosine Similarity)
Embeddings    → sentence-transformers (all-MiniLM-L6-v2)
LLM API       → OpenAI GPT-3.5-turbo (or Gemini)
Resume Parse  → pdfplumber, python-docx
```

---

## 📁 Project Structure

```
AI-Career-Assistant/
│
├── app.py                    ← Main Streamlit application
├── requirements.txt          ← Python dependencies
├── .env.example              ← Environment variable template
├── .gitignore
│
├── utils/
│   ├── __init__.py
│   ├── resume_parser.py      ← PDF/DOCX text + skill extraction
│   ├── ats_score.py          ← TF-IDF cosine similarity scoring
│   ├── interview_generator.py← LLM + fallback question bank
│   └── chatbot.py            ← GPT-backed career advisor
│
├── models/                   ← (Reserved for custom models)
├── data/                     ← (Reserved for datasets)
├── assets/                   ← Images, logo
├── .streamlit/
│   └── config.toml           ← Theme configuration
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/AI-Career-Assistant.git
cd AI-Career-Assistant
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Set up environment variables
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 5. Run the app
```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

---

## 🔑 API Key Setup

The app works **without an API key** using the built-in fallback engine.
To unlock full AI power, add your key in the sidebar or in `.env`:

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

Get a free API key at [platform.openai.com](https://platform.openai.com).

---

## 🧠 AI Concepts Used

| Concept | Where Used |
|---|---|
| **TF-IDF** | ATS score keyword matching |
| **Cosine Similarity** | Resume ↔ Job Description comparison |
| **Sentence Embeddings** | Semantic similarity (sentence-transformers) |
| **LLM Prompting** | Interview questions + chatbot responses |
| **Named Entity Recognition** | Skill & education extraction (spaCy) |
| **Text Classification** | Skill categorization |

---

## 🌐 Deployment

### Streamlit Cloud (Recommended – Free)
1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repo → set `app.py` as main file
4. Add `OPENAI_API_KEY` in **Secrets**

### Hugging Face Spaces
1. Create a new Space → select Streamlit SDK
2. Upload all files or link GitHub repo
3. Add secret in Space settings

### Render
```bash
# render.yaml is automatically detected
# Set environment variables in Render dashboard
```

---

## 📊 Interview Questions to Expect

- How do you calculate the ATS score?
- Why cosine similarity over Euclidean distance?
- Difference between TF-IDF and sentence embeddings?
- How does the chatbot handle context between messages?
- What is the fallback mechanism when no API key is present?
- How would you scale this to 10,000 users?

---

## 🔮 Future Improvements

- [ ] Fine-tuned LLM on career-specific data
- [ ] Voice-based mock interview (speech-to-text + TTS)
- [ ] Real-time resume rewriting suggestions
- [ ] LinkedIn profile analyzer
- [ ] Multilingual support
- [ ] Authentication + user dashboard with history
- [ ] Company-specific interview preparation

---

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch: `git checkout -b feature/AmazingFeature`
3. Commit changes: `git commit -m 'Add AmazingFeature'`
4. Push: `git push origin feature/AmazingFeature`
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for details.

---

## 🙋 Author

**konda tej akhilesh**
- LinkedIn: [linkedin.com/in/tejakhilesh-konda-](https://www.linkedin.com/in/tejakhilesh-konda-)
- GitHub: [@tejakhileshkonda-ops](https://github.com/tejakhileshkonda-ops)
- Email: your.email@example.com

---

<div align="center">
⭐ Star this repo if you found it helpful!
</div>
