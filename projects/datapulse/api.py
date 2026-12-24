"""DataPulse quality-check API."""

from typing import Any

import pandas as pd
from fastapi import FastAPI, File, UploadFile

from src.quality import validate_events

app = FastAPI(title="DataPulse API", version="1.0.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "datapulse"}


@app.post("/quality/check")
async def quality_check(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        return {"passed": False, "score": 0.0, "issues": ["csv_required"]}
    frame = pd.read_csv(file.file)
    return validate_events(frame).as_dict()
