# 01 Student Performance Predictor

Training data is seeded synthetic data, not student records. The API compares linear regression, random forest and gradient boosting on an unseen 20% split. The displayed error band is a descriptive holdout statistic, not a calibrated prediction interval.

Exercise: Remove attendance from the feature matrix, rebuild the app and compare holdout MAE. Stretch: Generate a second population with a different attendance relationship and quantify the performance change.

## Run locally

Open `index.html` in a browser to run the exported model. For the reproducible Python models and optional local API, install `requirements.txt` and run `python -m uvicorn main:app`. Open `/docs` to explore the API.
