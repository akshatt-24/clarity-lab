# ClarityLab

Upload a lab report PDF and get a plain-English explanation of every result outside its reference range, with common causes and questions to ask your doctor. Results are saved per user and tracked over time.

> Educational project. It does not provide medical advice, diagnosis or treatment.

**Supported reports:** text-based PDFs containing a CBC (complete blood count) and/or HbA1c. Scanned images and other panels (lipid, liver, kidney, thyroid) are rejected with a clear message rather than guessed at.

## How it works

```
PDF ─► pdfplumber text ─► detect report type(s) ─► row parsers (CBC, HbA1c)
    ─► range analysis (LOW / NORMAL / HIGH) ─► validator (dedupe, numeric check)
    ─► for abnormal values: Qdrant retrieval (knowledge base) + LLM (Groq, Gemini fallback)
    ─► saved to Postgres, shown in the UI
```

Design choices worth knowing:

- **Values and statuses are computed in code, never by the LLM.** The model only writes explanations; if no LLM is reachable, a plain template explanation is used.
- Only test names, values and ranges are sent to the LLM, never the document. The PDF is deleted right after parsing.
- Every report is scoped to its owner. The API verifies Clerk JWTs (RS256 via JWKS).
- A PDF with no recognised results is rejected, never reported as "all normal".

## Stack

| Layer | Tech |
|---|---|
| Frontend | Next.js 16 (App Router), React 19, Tailwind 4, Recharts, Clerk |
| Backend | FastAPI, SQLAlchemy, pdfplumber, PyJWT |
| Data | PostgreSQL (SQLite for quick local runs), Qdrant (vector search) |
| AI | fastembed (all-MiniLM-L6-v2) for retrieval; Groq Llama 3.3 70B, Gemini 2.5 Flash fallback |

## Repository structure

```
backend/
  app/
    main.py              FastAPI app, CORS, table creation
    core/                config.py (env), auth.py (Clerk JWT -> user)
    api/routes/          reports.py (upload/history/detail/delete), analytics.py (trends)
    services/            pipeline, parser/ (detector, router, HbA1c), biomarker_parser (CBC rows),
                         range_analyzer, validator, retriever (Qdrant), llm_service,
                         report_explanation_service, report_history_service
    models/ repositories/ schemas/ db/ utils/
  tests/                 pytest: range logic, parsers, API, auth isolation
  requirements.txt
frontend/
  app/                   landing, /auth, /dashboard (upload, reports, analytics, settings)
  components/ lib/api/   UI components, axios client with Clerk token
data/knowledge_base/     markdown notes used for retrieval
scripts/                 seed_qdrant.py, make_sample_reports.py
docs/                    Architecture, ChangeLog, project status, references, synthetic sample PDFs
render.yaml docker-compose.yml .env.example
```

## Run locally

Requires Python 3.12, Node 20+, and (optionally) Docker for Qdrant.

```bash
cp .env.example .env            # set GROQ_API_KEY and/or GEMINI_API_KEY; AUTH_DISABLED=true for no login
docker compose up -d qdrant     # vector DB (Postgres optional: SQLite is the default)

python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
python scripts/seed_qdrant.py                          # one-off: load the knowledge base
uvicorn backend.app.main:app --reload                  # http://localhost:8000/docs

cd frontend && cp .env.example .env.local              # add your Clerk keys
npm install && npm run dev                             # http://localhost:3000
```

Tests: `pip install -r backend/requirements-dev.txt && pytest backend/tests`

## Deploy (free tiers)

1. **Postgres:** create a [Neon](https://neon.tech) project; copy the connection string (`DATABASE_URL`).
2. **Qdrant:** create a free [Qdrant Cloud](https://cloud.qdrant.io) cluster; set `QDRANT_URL` and `QDRANT_API_KEY` in your local `.env`, then run `python scripts/seed_qdrant.py` once.
3. **Clerk:** create an application; note the publishable key, secret key and the Frontend API URL (this is `CLERK_ISSUER`, e.g. `https://example-12.clerk.accounts.dev`).
4. **Backend on [Render](https://render.com):** New → Blueprint → select this repo (`render.yaml`), then fill in the environment variables. The free service sleeps when idle, so the first request after a pause takes about a minute.
5. **Frontend on [Vercel](https://vercel.com):** import the repo, set *Root Directory* to `frontend`, and add `NEXT_PUBLIC_API_URL` (the Render URL), `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY`.
6. Back on Render, set `CORS_ORIGINS` to your Vercel URL and redeploy.

Clerk's development instance works on `*.vercel.app`; a production instance needs your own domain.

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/reports/upload` | Analyze a PDF (max 5 MB) |
| GET | `/reports/history` | Your reports, newest first |
| GET | `/reports/{id}` | One saved report |
| DELETE | `/reports/{id}` | Delete a report and its results |
| GET | `/analytics/trends` | Each biomarker across your reports |
| GET | `/health` | Health check |

All except `/health` require a Clerk bearer token.

## Limitations

Only CBC and HbA1c are parsed; reference ranges come from the report itself (HbA1c and eAG use standard adult limits). Output is educational and has not been clinically validated.
