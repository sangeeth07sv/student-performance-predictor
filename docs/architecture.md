# Architecture

Next.js serves a static dashboard on Vercel. FastAPI on Render validates inputs, predicts using a fitted linear model, and records history in Supabase Postgres. The browser stores a random session token; the database stores only its hash. There is no account sign-in.

For a self-hosted database, after applying the SQL migration, insert a row in `handbook_private.api_access` for `student-performance-predictor` with the SHA-256 hex digest of a randomly generated service credential. Store the plaintext credential only in the backend environment. Never put it in the frontend.
