# Model development

Deterministic synthetic data generation and training live in `../backend/app/ai/training.py`. Evaluation reports MAE, R², permutation importance, and the 80th percentile absolute error from a seeded 20% holdout. Run the API and query the evaluation endpoint to reproduce the metrics.
