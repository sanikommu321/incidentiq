"""FairCredit scoring API with explicit governance metadata."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.model import FEATURES, make_applicants, train_model

app = FastAPI(title="FairCredit API", version="1.0.0")
_training_frame = make_applicants()
_model = train_model(_training_frame)


class Applicant(BaseModel):
    income: float = Field(ge=25_000, le=250_000)
    debt_ratio: float = Field(ge=0, le=1)
    credit_history_years: float = Field(ge=0, le=60)
    late_payments: int = Field(ge=0, le=30)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "faircredit", "model_version": "3.2"}


@app.post("/score")
def score(applicant: Applicant) -> dict[str, object]:
    probability = float(_model.predict_proba([[getattr(applicant, field) for field in FEATURES]])[0, 1])
    return {"default_probability": round(probability, 4), "decision_band": "review" if probability >= 0.35 else "standard", "model_version": "3.2", "human_review_required": probability >= 0.35}
