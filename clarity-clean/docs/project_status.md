# ClarityLab: Project Status

**State:** v1.0 code complete and tested locally (backend tests 26/26 pass, frontend typecheck and production build pass, API exercised end to end with sample PDFs). Not yet deployed.

**Next:** deploy (see README, "Deploy"), then smoke-test on the live URLs: sign up, upload `docs/samples/*.pdf`, check Reports and Analytics.

**Resume pointers**
- Backend entry: `backend/app/main.py`; run from the repo root as `uvicorn backend.app.main:app`.
- Local dev without login: `AUTH_DISABLED=true`. Never set in production.
- Qdrant must be seeded once: `python scripts/seed_qdrant.py`.
- Supported reports: CBC, HbA1c. Adding a panel means a new parser in `services/` plus a router entry.

**Known limits:** no OCR; Render free tier sleeps when idle; Clerk dev keys needed on `*.vercel.app`; local databases created before this version need `users.email` made nullable (or recreate the tables).
