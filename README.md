# HireGenie

**AI-Powered Job Application Intelligence Engine**

Upload your resume and paste a job posting. HireGenie runs 7 AI analysis modules in sequence — each building on the last — to produce a complete application intelligence package.

## The 7-Module Pipeline

| Module | Name | What It Does |
|--------|------|-------------|
| 1 | Resume-Job Fit Analyzer | Fit score, gap analysis, keyword mapping, strengths/weaknesses |
| 2 | ATS Optimization Engine | Optimized resume with ATS keywords, formatting fixes, impact rewrites |
| 3 | Company Intelligence Brief | Company culture, recent news, competitors, insider talking points |
| 4 | Interview Preparation Suite | 30+ tailored questions with STAR-framework answers |
| 5 | Cover Letter Generator | Two tone-calibrated versions (formal + conversational) |
| 6 | Salary Negotiation Playbook | Market range, negotiation scripts, total comp analysis |
| 7 | Application Strategy Report | Priority score, networking plan, follow-up timeline, elevator pitch |

Each module receives accumulated context from all previous modules. Interview prep knows your resume gaps. Cover letters reflect company intel. Everything is connected.

## Tech Stack

**Backend:** Python 3.12 / FastAPI / SQLAlchemy / PostgreSQL / Redis
**Frontend:** Next.js 15 / React 19 / Tailwind CSS
**AI:** Claude API (Anthropic) — 7-module sequential pipeline with context threading
**Infrastructure:** Docker / Render

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16+
- Redis 7+

### Using Docker Compose

```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY=your-key-here

# Start all services
docker-compose up -d
```

API: http://localhost:8000
Frontend: http://localhost:3000

### Manual Setup

**Backend:**

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Edit with your settings
uvicorn main:app --reload
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Sign in |
| GET | `/api/auth/me` | Get current user |
| POST | `/api/analysis/upload-resume` | Upload resume (PDF/DOCX) |
| GET | `/api/analysis/resumes` | List saved resumes |
| POST | `/api/analysis/start` | Start analysis pipeline |
| GET | `/api/analysis/jobs` | List analysis jobs |
| GET | `/api/analysis/jobs/{id}` | Get job status/progress |
| GET | `/api/analysis/report/{id}` | Get completed report |

## Project Structure

```
├── backend/
│   ├── api/                  # FastAPI route handlers
│   │   ├── auth.py           # Authentication endpoints
│   │   └── analysis.py       # Resume upload, analysis, reports
│   ├── models/
│   │   ├── database.py       # SQLAlchemy ORM models
│   │   └── schemas.py        # Pydantic request/response schemas
│   ├── services/
│   │   ├── auth.py           # JWT authentication
│   │   ├── resume_parser.py  # PDF/DOCX text extraction
│   │   ├── job_scraper.py    # Job posting URL scraper
│   │   ├── orchestrator.py   # Pipeline orchestration engine
│   │   └── modules/          # 7 AI analysis modules
│   │       ├── base.py       # Base module with Claude API integration
│   │       ├── m1_fit_analyzer.py
│   │       ├── m2_ats_optimizer.py
│   │       ├── m3_company_intel.py
│   │       ├── m4_interview_prep.py
│   │       ├── m5_cover_letter.py
│   │       ├── m6_salary_negotiation.py
│   │       └── m7_application_strategy.py
│   ├── config.py             # Settings via pydantic-settings
│   ├── database.py           # Async SQLAlchemy engine
│   ├── main.py               # FastAPI app entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js App Router pages
│   │   │   ├── page.tsx              # Landing page
│   │   │   ├── login/page.tsx        # Login
│   │   │   ├── register/page.tsx     # Registration
│   │   │   ├── dashboard/page.tsx    # Analysis history
│   │   │   ├── new-analysis/page.tsx # Upload & start analysis
│   │   │   └── report/[id]/page.tsx  # Full report view
│   │   ├── components/       # Reusable UI components
│   │   └── lib/api.ts        # API client
│   ├── package.json
│   └── tailwind.config.js
└── docker-compose.yml
```

## Pricing Tiers

| Tier | Price | Analyses/Month |
|------|-------|---------------|
| Free | $0 | 2 (Modules 1+2 only) |
| Starter | $14.99/mo | 10 full analyses |
| Pro | $29.99/mo | Unlimited |
| Career Coach | $79.99/mo | 25 client profiles |
| Per Application | $4.99 | Single full analysis |

---

Vanglorius Digital Ventures LLC — 2026
