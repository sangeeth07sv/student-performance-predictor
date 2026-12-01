# API

- GET /health reports process readiness.
- GET /history returns up to 20 recent saved predictions.
- POST /history accepts the ordered feature array, validates it, predicts, and saves the result. It returns the prediction and current history.

Both history routes require the randomly generated 64-character hex browser session token in the X-Prediction-Session header. See /docs for the regression endpoints.
