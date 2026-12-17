# MSME Circular Matcher

MSME Circular Matcher is a web application for managing government scheme circulars and assessing their potential relevance to small businesses. Administrators upload circular PDFs; the backend processes them for retrieval. Authenticated users can request eligibility guidance with cited circular clauses.

## Architecture

![MSME Circular Matcher full system request-response flow](docs/msme-circular-matcher-architecture.png)

The supplied diagram illustrates the intended end-to-end flow. A few parts are conceptual and differ from the current code:

- The frontend is React with Vite, not Next.js.
- Circular ingestion uses a Python worker that consumes a Redis queue, not Celery.
- Business registry lookups use bundled sample profiles; there is no live Udyam registry connection or separately hosted MCP server.
- Embeddings are currently deterministic placeholder vectors, not model-generated semantic embeddings. Dense retrieval results should not be treated as meaningful until a real embedding model is integrated.
- The eligibility stream endpoint is `/api/eligibility/stream`.

## Features

- Email/password authentication and optional Google sign-in.
- Role-based access: admins manage circulars; authenticated users can run eligibility assessments.
- PDF upload, duplicate detection, background parsing and chunk indexing.
- Hybrid retrieval using PostgreSQL full-text search and pgvector, fused with reciprocal rank fusion.
- Eligibility answers streamed to the browser with circular citations.
- Audit events for protected actions and assessments.

## Project layout

```text
backend/     FastAPI API, ingestion worker, database migrations and tests
frontend/    React + Vite web application
docs/        Project architecture diagram
```

## Requirements

- Python 3.14 or newer
- Node.js and npm
- PostgreSQL with the `vector` extension available
- Redis
- A Groq API key

## Configuration

From the repository root, copy the example environment files:

```powershell
Copy-Item backend\.env.example backend\.env
Copy-Item frontend\.env.example frontend\.env
```

Set the required backend values in `backend/.env`:

- `DATABASE_URL`: PostgreSQL connection string.
- `GROQ_API_KEY`: API key used for answer generation.
- `JWT_SECRET_KEY`: a unique secret of at least 32 characters. Generate one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `REDIS_URL`: Redis connection string; defaults to `redis://localhost:6379/0`.

To enable Google sign-in, configure the same OAuth web client ID as `GOOGLE_CLIENT_ID` in `backend/.env` and `VITE_GOOGLE_CLIENT_ID` in `frontend/.env`. Set `VITE_API_BASE_URL` if the API is not at `http://localhost:8000`. Configure `FRONTEND_ORIGINS` in the backend for the frontend origin you use.

Never commit `.env` files or put credentials in the example files.

## Database setup

With `DATABASE_URL` set in your PowerShell session, run both migrations in order from the repository root:

```powershell
psql "$env:DATABASE_URL" -f backend\infra\migrations\001_init.sql
psql "$env:DATABASE_URL" -f backend\infra\migrations\002_auth_rbac.sql
```

The first migration creates circular, ingestion, chunk and audit tables and enables pgvector. The second creates authentication tables.

## Run locally

Start the API from a terminal:

```powershell
Set-Location backend
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

Start the ingestion worker in a separate terminal, using the same backend virtual environment:

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
python -m flow1_ingestion.worker
```

Start the frontend in another terminal:

```powershell
Set-Location frontend
npm ci
npm run dev
```

The frontend is served at `http://localhost:5173`. The API health check is at `http://localhost:8000/health`, and interactive API documentation is at `http://localhost:8000/docs`.

## Authentication and sample data

New email/password accounts and Google sign-ins receive the `user` role. Circular upload and management require an admin account. To create the initial admin, set both `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` in `backend/.env` before starting the API. The bootstrap process does not change an existing account's role or password.

The bundled business profiles are demo data, not verified government records. Eligibility guidance depends on the submitted or sample business details and the circular clauses retrieved by the application; it is not an official eligibility determination.

## Frontend checks

Run these commands from `frontend/`:

```powershell
npm run lint
npm run build
```
