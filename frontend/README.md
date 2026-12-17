# MSME Circular Matcher frontend

Copy `.env.example` to `.env`. Set `VITE_GOOGLE_CLIENT_ID` to the Web OAuth client
ID configured in Google Cloud, and set `VITE_API_BASE_URL` when the backend is not
available at `http://localhost:8000`.

Run `npm install` once, then `npm run dev`. New email/password registrations and
Google sign-ins receive the `user` role. The backend grants circular-management
access only to Admin accounts provisioned by the operator.
