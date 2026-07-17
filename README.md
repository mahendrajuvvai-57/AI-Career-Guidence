# 🎓 AI Career Guidance Platform — IBM watsonx.ai + Flask

An AI-powered career guidance platform for students and early-career professionals, built with **Python Flask** and **IBM watsonx.ai Granite LLM** (`ibm/granite-4-h-small`).

> ⚠️ **Note:** `http://localhost:5001` is a **local URL** — it only works on your own computer **while the server is running**. Follow the setup steps below to run it.

---

## 🚀 Quick Start (Run Locally)

### Option 1 — Double-click launcher (easiest)
```
Double-click  START.bat
```
Opens a terminal, starts the server, and opens your browser at `http://localhost:5001` automatically.

### Option 2 — Command line
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
python app.py

# 3. Open your browser at:
http://localhost:5001
```

> Keep the terminal window open while using the app.

---

## 📁 Project Structure

```
AI-Career-Guidance/
├── app.py                  # Flask backend — 8 API routes
├── config.py               # Configuration loader
├── watsonx_client.py       # IBM watsonx.ai Granite chat client (5 AI methods)
├── requirements.txt        # Python dependencies
├── config.env              # IBM watsonx.ai credentials
├── run.py                  # Auto-launcher with browser open
├── START.bat               # Windows one-click launcher
├── static/
│   ├── css/style.css       # Responsive stylesheet (430 lines)
│   └── js/app.js           # Frontend JavaScript (307 lines)
└── templates/
    └── index.html          # 7-tab responsive UI (444 lines)
```

---

## ✨ Features

| Tab | AI-Generated Output |
|-----|---------------------|
| 🔍 **Career Paths** | Top 3 ranked career paths — job titles, salary ranges, 5-year growth outlook, strengths analysis |
| 📊 **Skill Gap Analysis** | Required vs current skills, priority matrix, targeted learning resources |
| 🗺️ **Learning Roadmap** | 3-phase plan (Foundation → Core → Job Ready) with named courses and certifications |
| 📋 **Full Career Report** | Multi-section report with executive summary and 2-year action plan |
| 🎯 **Interview Prep** | 10 Q&A strategies, technical topics, portfolio tips, salary negotiation |
| 📱 **Responsive UI** | Works on mobile, tablet, and desktop |

---

## ⚙️ Configuration

The `config.env` file contains IBM watsonx.ai credentials:

```
IBM_API_KEY=<your-api-key>
IBM_PROJECT_ID=1a354b53-79c3-424e-ae9b-7aa5c2fc7afa
IBM_ENDPOINT=https://us-south.ml.cloud.ibm.com
IBM_MODEL_ID=ibm/granite-4-h-small
FLASK_PORT=5001
```

---

## 🔌 API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET  | `/`                       | Main dashboard UI |
| POST | `/api/career-paths`       | Top 3 career path recommendations |
| POST | `/api/skill-gap`          | Skill gap analysis for target role |
| POST | `/api/learning-roadmap`   | Phased learning roadmap |
| POST | `/api/full-report`        | Complete multi-section career report |
| POST | `/api/interview-prep`     | Interview preparation guide |
| GET  | `/api/history`            | Session report history |
| GET  | `/api/health`             | Health check + model info |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│  Presentation Layer                          │
│  Flask Templates (HTML/CSS/JS) — 7-tab UI   │
├─────────────────────────────────────────────┤
│  Application Layer                           │
│  Profile normalization, prompt construction  │
│  Input validation, session management        │
├─────────────────────────────────────────────┤
│  AI Integration Layer                        │
│  IBM watsonx.ai — ibm/granite-4-h-small      │
│  Chat API (/ml/v1/text/chat)                 │
│  5 specialized system personas               │
└─────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **AI Model** | IBM watsonx.ai — `ibm/granite-4-h-small` (Chat API) |
| **Backend** | Python 3.11 · Flask 3.0 · ibm-watsonx-ai SDK v1.5 |
| **Frontend** | Vanilla HTML5 / CSS3 / JavaScript ES6+ |
| **Prompting** | 5 specialized system personas + structured user prompts |
| **Auth** | IBM IAM API Key (watsonx.ai Runtime) |
| **Deploy** | `python app.py` or `gunicorn` (port 5001) |

---

## 🏭 Production Deployment

```bash
gunicorn -w 4 -b 0.0.0.0:5001 app:app
```

---

*Built as an Agentic AI project demonstrating IBM watsonx.ai Granite LLM for real-world career guidance.*
