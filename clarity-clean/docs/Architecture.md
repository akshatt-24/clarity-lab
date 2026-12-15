# Architecture (as of v1.0)

```
Browser (Next.js + Clerk) ──Bearer JWT──► FastAPI ──► Postgres (users, reports, biomarkers)
                                            ├──► Qdrant (knowledge-base vectors)
                                            └──► Groq / Gemini (explanation text only)
```

## Request flow: POST /reports/upload
1. `core/auth.py` verifies the Clerk JWT (RS256, JWKS from `CLERK_ISSUER`, `azp` must be an allowed origin) and gets or creates the `User`.
2. `api/routes/reports.py` validates extension, size and `%PDF` header, writes a temp file (deleted in `finally`).
3. `services/parser/router.py` extracts text once, `detector.py` finds every report type present (whole-token keyword scoring), and the CBC and HbA1c parsers run as needed.
4. `range_analyzer.py` computes LOW/NORMAL/HIGH from the printed reference range (handles `a - b`, `< x`, `> x`, `up to x`, thousands separators, unit digits).
5. `validator.py` drops non-numeric rows and duplicates. No results means HTTP 422.
6. `report_explanation_service.py` retrieves knowledge-base passages per abnormal value, makes one LLM call for explanations, and merges them onto the code-computed values. LLM failure falls back to template text.
7. `pipeline.py` saves the report and biomarkers in one transaction.

## Data model
`users(id, clerk_id, email?)` → `reports(id, user_id, file_name, summary, uploaded_at)` → `biomarkers(id, report_id, test_name, value, reference_range, status, explanation, possible_causes, questions_to_ask, disclaimer)`.
Tables are created at startup (`create_all`). All ids are string UUIDs, so SQLite and Postgres both work.

## Frontend
App Router pages under `/dashboard`; `AuthBridge` registers Clerk's `getToken` with the axios client so every call carries a token. Analytics reads `/analytics/trends`.
