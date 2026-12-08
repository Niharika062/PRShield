import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="PRShield API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

bundle = joblib.load("model.joblib")
model = bundle["model"]
feature_cols = bundle["columns"]


class PredictRequest(BaseModel):
    summary: str = ""
    files_changed: int = 1
    lines_added: int = 0
    lines_deleted: int = 0
    tests_changed: bool = False
    author_experience: float = 1.0
    prev_changes: float = 0.0


@app.post("/predict")
def predict_risk(req: PredictRequest):
    row = {
        "files_changed": req.files_changed,
        "lines_added": req.lines_added,
        "lines_deleted": req.lines_deleted,
        "tests_changed": int(req.tests_changed),
        "author_experience": req.author_experience,
        "prev_changes": req.prev_changes,
    }
    X_input = pd.DataFrame([{col: row.get(col, 0) for col in feature_cols}])
    prob_buggy = float(model.predict_proba(X_input)[0][1])
    return {
        "risk_score": round(prob_buggy, 4),
        "buggy_prediction": int(prob_buggy >= 0.5),
        "reason": f"Scored by RandomForest model ({len(feature_cols)} features)",
    }


@app.get("/commits")
def get_commits(limit: int = 50):
    df = pd.read_csv("dataset.csv").fillna("")
    items = []
    for _, r in df.head(limit).iterrows():
        buggy_flag = str(r.get("buggy", "0")).strip() in ("1", "1.0", "True", "true")
        items.append({
            "hash": str(r.get("hash", "")),
            "message": str(r.get("message", "")),
            "lines_added": int(float(r.get("lines_added", 0) or 0)),
            "lines_deleted": int(float(r.get("lines_deleted", 0) or 0)),
            "risk_score": 0.82 if buggy_flag else 0.22,
        })
    return items