"""Small FastAPI surface for ForecastFlow predictions."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.forecastflow import load_demand, seasonal_naive

app = FastAPI(title="ForecastFlow API", version="1.0.0")
DATA_PATH = Path(__file__).parent / "data" / "sample_demand.csv"


class ForecastRequest(BaseModel):
    sku: str = Field(min_length=3, description="Product identifier")
    horizon: int = Field(default=7, ge=1, le=30)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "forecastflow"}


@app.post("/forecast")
def forecast(request: ForecastRequest) -> dict[str, object]:
    frame = load_demand(DATA_PATH)
    series = frame.loc[frame["sku"] == request.sku]
    if series.empty:
        raise HTTPException(status_code=404, detail=f"Unknown SKU: {request.sku}")
    values = seasonal_naive(series, request.horizon)
    return {"sku": request.sku, "horizon": request.horizon, "method": "seasonal_naive", "forecast": [round(v, 2) for v in values]}
