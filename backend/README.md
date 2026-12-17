# MSME Circular Matcher backend

## Authentication and roles

Run `infra/migrations/002_auth_rbac.sql` against the configured PostgreSQL database
after `001_init.sql`. The API refuses protected requests without a valid bearer JWT.
JWT sessions expire after 60 minutes by default and are revoked when the user logs
out. Roles are loaded from PostgreSQL on each request, so changing an account's role
takes effect immediately.

- `admin`: upload circulars, view ingestion status, supersede circulars, and run
  eligibility assessments.
- `user`: run eligibility assessments only.

Public email/password registration and Google sign-in always create the `user` role.
There is no public role-selection or role-promotion endpoint. Set
`BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` together to create the
initial administrator. Bootstrap is insert-only: it will not reset the password or
promote an existing user.

## Eligibility business profiles

The profile selector includes three built-in sample businesses for demonstration;
they are not fetched from a live Udyam registry. Users can instead enter their
business details for a single assessment. Custom profiles are not saved as reusable
profiles or verified against government records, so eligibility guidance is based
on the information provided and retrieved policy clauses.

## Local configuration

Copy `.env.example` to `.env`, provide the existing database and Groq settings, and
set a unique `JWT_SECRET_KEY` of at least 32 characters. For example, generate one
with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

To enable Google sign-in:

1. Create a Google OAuth client ID for a Web application.
2. Add the frontend origin (for example `http://localhost:5173`) to its authorized
   JavaScript origins.
3. Set the same client ID in `GOOGLE_CLIENT_ID` in the backend environment and
   `VITE_GOOGLE_CLIENT_ID` in `frontend/.env`.
4. Configure `VITE_API_BASE_URL` in `frontend/.env` if the API is not at
   `http://localhost:8000`.

`FRONTEND_ORIGINS` is a JSON array of allowed frontend origins. In production, use
HTTPS and restrict it to the deployed frontend origin. Never commit `.env` files.

## Run

After applying both SQL migrations and configuring `.env`, start the API from this
directory with `uvicorn main:app --reload`. Start the existing ingestion worker
separately with `python -m flow1_ingestion.worker`.