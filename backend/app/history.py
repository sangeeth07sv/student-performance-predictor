import hashlib
import json
import os
import urllib.error
import urllib.request
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException
from .ai.training import router as predictions

history = APIRouter(prefix="/history")
Session = Annotated[str, Header(alias="X-Prediction-Session", pattern="^[a-f0-9]{64}$")]
predict = next(route.endpoint for route in predictions.routes if route.path.endswith("/predict"))

def database(session, values=None, prediction=None):
    try:
        key = os.environ["SUPABASE_ANON_KEY"]
        digest = hashlib.sha256(os.environ["HISTORY_SERVICE_KEY"].encode()).hexdigest()
        request = urllib.request.Request(
            os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/rpc/handbook_prediction_history",
            data=json.dumps({
                "p_project": "student-performance-predictor", "p_secret_hash": digest,
                "p_session_hash": hashlib.sha256(session.encode()).hexdigest(),
                "p_inputs": values, "p_prediction": prediction,
            }).encode(),
            headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=8) as response:
            return json.load(response)
    except (KeyError, OSError, ValueError):
        raise HTTPException(status_code=503, detail="Prediction history unavailable") from None

@history.get("")
def get_history(session: Session):
    return database(session)

@history.post("")
def save_prediction(values: list[float | str], session: Session):
    prediction = predict(values)
    return {"prediction": prediction, "history": database(session, values, prediction)}
