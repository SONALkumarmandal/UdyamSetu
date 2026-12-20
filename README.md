# UdyamSetu — AI-Powered RAG-Based Scheme Eligibility Assistant

UdyamSetu helps users explore whether government scheme circulars may be relevant
to a small business. An administrator uploads circular PDFs. The application
extracts and indexes their text, then an authenticated user can ask a question
about possible eligibility and receive an AI-generated answer with citations to
retrieved circular clauses.

> **Important:** This is a prototype for guidance, not an official government
> eligibility decision. Its sample business profiles are demo data, and its
> current embeddings are placeholders (see [Current limitations](#current-limitations)).

## Start here

The application has two main workflows:

1. **Circular ingestion:** An administrator uploads a PDF. The API saves it,
   records a job, and puts that job on Redis. A separate worker extracts and
   indexes the PDF text in PostgreSQL.
2. **Eligibility assessment:** A signed-in user submits business details and a
   question. The API searches indexed circular text, sends the profile and
   retrieved clauses to a Groq-hosted language model, and streams the answer and
   citations back to the browser.

The picture below shows those workflows and the main services involved.

![UdyamSetu current system flow](docs/msme-circular-matcher-architecture.png)

## How the workflows work

### 1. Uploading and indexing a circular

1. An administrator uploads a PDF and enters its circular details in the React
   web app.
2. FastAPI checks the upload's SHA-256 content hash. If the same file has already
   been uploaded, it skips creating a duplicate.
3. The API saves the PDF under `backend/storage/circulars/`, creates circular
   and ingestion-job records in PostgreSQL, and pushes a job onto a Redis list.
4. The standalone Python worker takes the job from Redis, extracts text from the
   PDF, splits it into chunks, and stores the chunks in PostgreSQL.
5. The job status is updated as the worker processes the file. The database
   stores both full-text search data and a vector for each chunk.

The API and worker are separate processes. Keep Redis running and start the
worker if you want uploaded PDFs to be processed. The PDF files are stored on
the local filesystem; PostgreSQL stores their records and searchable chunks.

### 2. Asking an eligibility question

1. The user signs in and submits a question with either custom business details
   or one of the bundled demo profiles.
2. The API checks the user's session and retrieves circular clauses using two
   search methods: PostgreSQL full-text search and pgvector ranking.
3. Reciprocal Rank Fusion (RRF) combines the ranked results from both searches.
4. The backend sends the business profile, question, and retrieved clauses to
   the configured Groq language model. The model is instructed to ground its
   response in those clauses.
5. FastAPI streams the profile, citations, answer text, and completion event to
   the frontend using Server-Sent Events (SSE). The assessment is also recorded
   in the audit log.

This is **Retrieval-Augmented Generation (RAG)**: the application retrieves
relevant source text first, then gives that text to an LLM as context for its
answer. The model is not trained on the uploaded circulars.

## Current limitations

- **Embeddings are placeholders.** The current embedder creates deterministic
  hash-derived vectors; they do not represent semantic meaning. The lexical
  full-text search still works, but vector similarity should not be treated as
  meaningful semantic search until a real embedding model is integrated.
- **Business profiles are not live registry data.** Users can submit details,
  or use one of three bundled demo profiles. The in-process registry helper is
  not connected to the live Udyam registry and is not a separately hosted MCP
  server.
- **Circular superseding is manual.** An administrator calls the supersede API
  after the replacement circular has finished ingestion. The worker does not
  automatically detect superseded circulars.
- **Uploaded PDFs are local files.** The worker must be able to access the same
  `backend/storage/circulars/` files that the API saved. This setup is intended
  for local use, not for separate machines without shared file storage.
- **The answer is guidance, not a decision.** Results depend on the submitted
  profile, retrieved clauses, and LLM output. Check the original circular and
  official scheme guidance before acting.
- **Assessment data is sent to Groq.** The business profile, question, and
  retrieved circular clauses are sent to the configured Groq API for answer
  generation. Do not submit confidential information unless that use fits your
  privacy requirements and the provider's terms.

## Technology at a glance

| Part | Technology | What it does |
| --- | --- | --- |
| Web app | React, Vite | Login, circular management, and eligibility results |
| API | Python, FastAPI, Pydantic | Authentication, uploads, search, and streaming responses |
| Database | PostgreSQL, pgvector | Users, circulars, chunks, full-text/vector search, and audit records |
| Background queue | Redis | Holds circular-ingestion jobs for the worker |
| PDF processing | pypdf and project chunking code | Extracts and divides circular text |
| LLM | Groq API | Generates an answer from the profile and retrieved clauses |
| Authentication | Password hashing, JWT-backed sessions | Protects user and administrator routes |

## Project layout

```text
backend/
  main.py                         FastAPI app and router registration
  flow1_ingestion/
    upload_circular/              Upload API, duplicate check, and database records
    parse_and_chunk/              PDF text extraction and chunking
    embed_and_index/              Embedding generation and chunk indexing
    worker.py                     Redis queue consumer
    supersede_diff/               Manual circular superseding operations
  flow2_eligibility/
    mcp_business_registry/        In-process sample profile lookup helpers
    hybrid_retrieval/             PostgreSQL full-text/vector search and RRF
    synthesis_and_stream/         Prompt construction and SSE answer generation
  shared/
    auth/                         Registration, login, sessions, and permissions
    audit/                        Audit event writing
    config/                       Environment settings and Groq client
    db/                           PostgreSQL connection and query helpers
    queue/                        Redis client and ingestion queue
  infra/migrations/               SQL schema migrations
  storage/circulars/              Locally saved uploaded PDFs
  tests/                          Backend unit tests
frontend/
  src/
    features/auth/                Login and registration UI
    features/circulars/            Admin circular management UI
    features/eligibility/          Eligibility form and streamed results
    services/api.js                Frontend-to-backend requests
docs/
  msme-circular-matcher-architecture.png
                                    Architecture diagram
```

## Run the project locally

### Requirements

- Python **3.14 or newer**
- Node.js and npm
- PostgreSQL with the `vector` extension (for example, a compatible Neon database)
- A Redis service reachable at `REDIS_URL`
- A Groq API key
- `psql`, if applying migrations from the command line

The frontend, API, and worker run locally. PostgreSQL and Groq may still be
hosted services, so their usage is subject to your provider's account limits and
pricing.

### 1. Create your environment files

Run these commands from the repository root. They copy the examples only if you
do not already have local environment files:

```powershell
if (-not (Test-Path backend\.env)) {
    Copy-Item backend\.env.example backend\.env
}
if (-not (Test-Path frontend\.env)) {
    Copy-Item frontend\.env.example frontend\.env
}
```

Edit `backend/.env` and set at least:

| Setting | Purpose |
| --- | --- |
| `GROQ_API_KEY` | Lets the backend call the Groq model |
| `DATABASE_URL` | PostgreSQL connection string; the database must support pgvector |
| `JWT_SECRET_KEY` | Secret used to sign sessions; use at least 32 characters |
| `REDIS_URL` | Redis connection string; defaults to `redis://localhost:6379/0` |

To generate a suitable JWT secret, run:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Other useful settings:

- `GROQ_MODEL` selects the model; the code has a default if you omit it.
- `FRONTEND_ORIGINS` is the JSON list of frontend URLs allowed to call the API.
- `JWT_TOKEN_TTL_MINUTES` controls session lifetime and defaults to 60 minutes.
- Set both `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` if you need to
  create the initial administrator. The password must be 12–128 characters.
  Bootstrap is insert-only: it will not change an existing user's password or
  role.
- `frontend/.env` uses `VITE_API_BASE_URL`; its local default is
  `http://localhost:8000`.

Never commit `.env` files or put real credentials in the example files.

### 2. Apply the database migrations

Apply the migrations in order, once, to your PostgreSQL database. From the
repository root, make the database URL available as `$env:DATABASE_URL` in the
PowerShell session, then run:

```powershell
psql "$env:DATABASE_URL" -f backend\infra\migrations\001_init.sql
psql "$env:DATABASE_URL" -f backend\infra\migrations\002_auth_rbac.sql
```

`001_init.sql` creates circular, ingestion-job, chunk, and audit tables and
enables pgvector. `002_auth_rbac.sql` creates user and session tables.

### 3. Install backend dependencies

From the repository root:

```powershell
Set-Location backend
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 4. Start the API, worker, and frontend

Start each part in its own PowerShell terminal. The API and worker commands must
run from the `backend` directory so the backend reads `backend/.env`.

**Terminal 1 — API**

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
uvicorn main:app --reload
```

**Terminal 2 — ingestion worker**

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
python -m flow1_ingestion.worker
```

**Terminal 3 — frontend**

```powershell
Set-Location frontend
npm ci
npm run dev
```

Open the frontend at `http://localhost:5173`. The API is at
`http://localhost:8000`; its interactive endpoint documentation is at
`http://localhost:8000/docs`, and its health endpoint is
`http://localhost:8000/health`.

## Accounts and permissions

- Anyone can register with email and password. New registrations receive the
  `user` role.
- Signed-in users can run eligibility assessments.
- Only administrators can view, upload, and supersede circulars.
- To bootstrap the first administrator, set both bootstrap settings before
  starting the API. If the account already exists, bootstrap will not promote
  it; role changes must be made by the operator in the database.
- Google sign-in is not part of the current login flow.

## Main API endpoints

| Method | Path | Who can use it | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Check API and database health |
| `POST` | `/api/auth/register` | Public | Register a user account |
| `POST` | `/api/auth/login` | Public | Sign in and receive a session |
| `GET` | `/api/auth/me` | Signed-in user | Get the current account |
| `POST` | `/api/auth/logout` | Signed-in user | Revoke the current session |
| `GET` | `/api/circulars` | Admin | List circulars and ingestion status |
| `POST` | `/api/circulars` | Admin | Upload a circular PDF |
| `POST` | `/api/circulars/supersede` | Admin | Manually supersede a circular |
| `GET` | `/api/eligibility/businesses` | Signed-in user | List bundled demo profiles |
| `POST` | `/api/eligibility/stream` | Signed-in user | Run an assessment and receive SSE events |

## Where to make changes

Use this map to find the code behind a feature before editing:

| If you want to change… | Start with… |
| --- | --- |
| Login, registration, or access rules | `backend/shared/auth/` |
| Circular upload or duplicate detection | `backend/flow1_ingestion/upload_circular/` |
| PDF extraction or chunk boundaries | `backend/flow1_ingestion/parse_and_chunk/` |
| The ingestion queue or worker | `backend/shared/queue/` and `backend/flow1_ingestion/worker.py` |
| Embedding generation | `backend/flow1_ingestion/embed_and_index/embedder.py` |
| Search ranking or RRF | `backend/flow2_eligibility/hybrid_retrieval/` |
| Demo business profiles | `backend/flow2_eligibility/mcp_business_registry/registry.py` |
| LLM prompt wording | `backend/flow2_eligibility/synthesis_and_stream/prompt.py` |
| Eligibility streaming behavior | `backend/flow2_eligibility/synthesis_and_stream/` |
| Frontend API calls | `frontend/src/services/api.js` |
| Login, circular, or eligibility screens | `frontend/src/features/` |
| Environment variables | `backend/shared/config/settings.py` and the `.env.example` files |
| Database schema | Add a new ordered SQL file in `backend/infra/migrations/` |

When changing the database schema, add a new migration rather than editing a
migration that may already have been applied. If you replace the embedding
implementation, keep the vector dimensions consistent with the database column
(`VECTOR(1536)`) or migrate the column and index too.

## Tests and checks

Run backend unit tests from `backend/`:

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
```

Run frontend checks from `frontend/`:

```powershell
Set-Location frontend
npm run lint
npm run build
```

## Troubleshooting

- **API fails to load settings:** Start it from `backend/` and check that
  `backend/.env` exists and has the required values.
- **Circular stays queued:** Confirm Redis is running, `REDIS_URL` is correct,
  and the ingestion worker is running in its own terminal.
- **Admin page returns “forbidden”:** A regular registration creates a `user`,
  not an admin. Configure the initial administrator before the account exists,
  or have the operator update the role.
- **No useful citations appear:** Confirm the PDF has finished ingestion and
  that its chunks are active. Remember that current vector embeddings are only
  placeholders; keyword/full-text matches are more meaningful at this stage.
- **Browser cannot reach the API:** Check `VITE_API_BASE_URL` in
  `frontend/.env` and ensure the backend `FRONTEND_ORIGINS` includes the
  frontend URL.

## Glossary

- **RAG:** Retrieval-Augmented Generation — find relevant source text, then
  provide it to an LLM as context for an answer.
- **Chunk:** A smaller piece of extracted circular text stored and searched
  independently.
- **Embedding:** A numeric representation of text used for vector similarity
  search. The current implementation is a placeholder, not a semantic model.
- **RRF:** Reciprocal Rank Fusion — a way to combine the ranked results from
  multiple search methods.
- **SSE:** Server-Sent Events — a one-way HTTP stream used to send the answer
  and citations from the API to the browser as they are produced.
