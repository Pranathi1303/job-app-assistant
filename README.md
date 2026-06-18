# Application Fit Analyst

A multi-agent AI system that analyzes how well a resume fits a job description — built with CrewAI, FastAPI, React, and MongoDB.

## What it does

Paste a job description and a resume (or upload it as a PDF), and four coordinating AI agents work through the analysis in sequence:

1. **Requirements Analyst** — extracts and structures the job's must-have skills, nice-to-haves, experience level, and core responsibilities from raw job-posting text.
2. **Gap Analyst** — compares the resume against those structured requirements and identifies strong matches, transferable skills, and genuine gaps.
3. **Summary Writer** — drafts a tailored 3-4 sentence professional summary connecting the candidate's background to the specific role.
4. **Fit Evaluator** — produces an honest 0-100 fit score and concrete, actionable suggestions to strengthen the application.

Each agent has a single, narrow responsibility and passes its output to the next — a core CrewAI design pattern that produces more reliable results than asking one agent to do everything at once.

## Why I built this

I built this while preparing my own job applications, which made the problem easy to stay motivated about: the tool is solving something I genuinely need. It's also a deliberate exercise in going beyond a single LLM call — most beginner GenAI projects are "prompt in, text out." This one required thinking about agent orchestration, structured hand-offs between agents, async job processing (since four sequential LLM calls take real time), and a frontend that communicates progress on a long-running task rather than just spinning a loader.

## Tech stack

| Layer | Technology |
|---|---|
| AI agents | CrewAI (multi-agent orchestration) |
| LLM | Google Gemini (gemini-1.5-flash) |
| Backend | FastAPI (Python), async background tasks |
| Database | MongoDB (via Motor, async driver) |
| Frontend | React (Vite) |
| PDF parsing | pypdf |

## Architecture

```
┌─────────────┐      POST /api/sessions      ┌──────────────┐
│   React UI   │ ───────────────────────────▶ │   FastAPI     │
│ (paste/PDF)  │ ◀─────────────────────────── │   Backend     │
└─────────────┘      poll GET /sessions/:id    └──────┬───────┘
                                                        │
                                          background task kicks off
                                                        │
                                                        ▼
                                          ┌─────────────────────────┐
                                          │   CrewAI Sequential Crew  │
                                          │                           │
                                          │  Requirements Extractor   │
                                          │           │               │
                                          │           ▼               │
                                          │     Gap Analyst           │
                                          │           │               │
                                          │           ▼               │
                                          │   Summary Writer          │
                                          │           │               │
                                          │           ▼               │
                                          │    Fit Evaluator          │
                                          └─────────────┬─────────────┘
                                                         │
                                                         ▼
                                                  MongoDB (results)
```

Analysis runs as a background task rather than blocking the HTTP request, since four sequential LLM calls can take 20-60+ seconds. The frontend polls the session endpoint until the analysis completes.

## Running locally

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB running locally (or a free MongoDB Atlas cluster)
- A free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`. Visit `http://localhost:8000/docs` for interactive API documentation.

### Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Project structure

```
backend/
  app/
    agents/      # CrewAI agent and crew definitions
    models/      # MongoDB document schemas
    routes/       # FastAPI endpoints
    services/     # Database connection
    main.py       # App entrypoint
frontend/
  src/
    App.jsx        # Main UI and state management
    ScoreDial.jsx  # Fit-score circular visualization
    api.js          # Backend API client
```

## What I'd build next

- Stream per-agent progress in real time (WebSockets) instead of polling
- Let users save and compare multiple analyses per job search
- Add a "rewrite my resume bullet" agent that suggests specific phrasing edits inline

## Author

Pranathi Kagithala — [GitHub](https://github.com/Pranathi1303) · [LinkedIn](https://www.linkedin.com/in/pranathi-kagithala/)
