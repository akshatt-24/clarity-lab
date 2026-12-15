# ChangeLog

## v1.0.0 — review and hardening
### Fixed
- `.gitignore` excluded `backend/app/models/` and `data/`, so the repo could not run.
- Startup crash: router imported from an empty module.
- A report with no parsed values was shown as "all normal"; it is now rejected (422).
- Range parsing: `< 5.7` was UNKNOWN, `7000` in `4,000 - 11,000` was HIGH, `M.C.H.` could swallow `M.C.H.C.`.
- Reports whose layout is `value range unit` were unparsed; multi-panel PDFs now run every matching parser.
- The LLM could overwrite parsed values and statuses; it now writes explanation text only.
- Detector matched substrings (`ALT` in `HEALTH`).
- TypeScript errors (`ClarityReport` import, `afterSignOutUrl`); normal-biomarker card rendered six times.
### Security
- Clerk JWT verification on every route; reports are owned by their user.
- Upload: PDF-only, size limit, magic-byte check, temp file deleted, no path traversal, generic errors.
- Removed DB URL printing and SQL echo; CORS from env; dependency vulnerabilities cleared (`npm audit`: 0).
- Report PDFs removed from the repo and its history.
### Added
- Analytics page (real per-biomarker trends), delete report, dashboard stats, sample PDFs.
- fastembed instead of sentence-transformers/Torch; config via env; Render blueprint; tests; README and docs.
### Removed
- Ask page, mock analytics/stats, unsupported "HIPAA / clinical-grade" claims, dead and empty files.
