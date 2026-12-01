# 01 Student Performance Predictor

Training data is seeded synthetic data, not student records. The API compares linear regression, random forest and gradient boosting on an unseen 20% split. The displayed error band is a descriptive holdout statistic, not a calibrated prediction interval.

Exercise: Remove attendance from the feature matrix, rebuild the app and compare holdout MAE. Stretch: Generate a second population with a different attendance relationship and quantify the performance change.

## Live app

- [Vercel dashboard](https://student-performance-predictor-navy.vercel.app/)
- [FastAPI documentation](https://sangeeth-student-performance-predictor-api.onrender.com/docs)

## Run locally

From the repository root, configure the backend with `.env.example` and export those variables in your shell, or use Docker Compose. Apply `backend/db/history.sql` in your Supabase project and provision this project's service credential as described in `docs/architecture.md`.

```sh
docker compose up --build backend
cd frontend
npm install
npm run dev
```

The browser client defaults to the production API. Set the API endpoint in `frontend/public/predictor.js` to `http://localhost:8000` when testing against a local backend.

The demo keeps up to 20 recent predictions per browser session. It accepts synthetic model inputs only. Browser storage preserves the private session across refreshes.
