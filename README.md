# AeroCareer AI

A personal career-intelligence workspace focused on **UAV, avionics, aerospace, electrical-electronics and defense-industry roles**.

The first version is deliberately a transparent, local-first MVP:
- Maintain a structured candidate profile without committing personal data.
- Store job opportunities in SQLite.
- Score opportunities against skills, interests and preferred roles with explainable keyword matching.
- Track application stages manually.
- Keep all application decisions and outreach under the user's control.

## Current status

This repository is the clean implementation of the project, not a fork or copy of another repository. The first milestone provides the local API and scoring foundation. External job-board integrations, automated collection, hosted authentication and email integrations are not enabled.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

python -m pip install -e ".[dev]"
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for the API documentation and http://127.0.0.1:8000/health for a health check.

## Configuration

Copy `.env.example` to `.env`. The database defaults to `./data/aerocareer.db`. Do not commit your real CV, contact details, API keys, passwords, tokens or database credentials.

Candidate profile data is supplied through the local API and stored in the local database. Keep backups private.

## API overview

- `GET /health` — health check
- `GET /profile` — current candidate profile
- `PUT /profile` — create or update profile
- `GET /jobs` — list opportunities
- `POST /jobs` — add an opportunity
- `GET /jobs/{job_id}/match` — explain the match score
- `PATCH /jobs/{job_id}/status` — update manual application status

## Development

```bash
ruff check .
pytest -q
```

## Roadmap

1. Local profile, job database, explainable matching and application tracking.
2. Import jobs from user-provided URLs / CSV with source and date metadata.
3. Carefully scoped public ATS integrations with rate limits and source attribution.
4. Optional private dashboard and deployment after authentication, privacy and database decisions are reviewed.

## Safety and privacy

AeroCareer AI does not submit job applications, send messages, or contact employers automatically. It does not bypass logins, CAPTCHAs or access controls. Verify every vacancy on the employer's official career page before applying. This repository contains example configuration only; keep personal profile data and secrets out of Git.