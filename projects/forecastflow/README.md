# ForecastFlow

ForecastFlow is an end-to-end demand forecasting project for retail operations. It is designed to demonstrate the complete applied-ML loop: reproducible data generation, leakage-safe features, an honest seasonal baseline, model evaluation, an API surface, and tests.

## Why this is portfolio-worthy

- Separates business-facing metrics from model metrics: MAE, RMSE, and WAPE.
- Uses a seasonal-naive baseline before introducing a gradient-boosted model.
- Builds lag and rolling features without using future observations.
- Exposes a typed FastAPI endpoint with validation and a health check.
- Generates deterministic data, so recruiters can reproduce the demo locally.

## Run it locally

```bash
cd projects/forecastflow
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_sample_data.py
pytest
uvicorn api:app --reload
```

Try `POST /forecast` with:

```json
{"sku":"SNK-104","horizon":7}
```

The browser dashboard is available from `index.html`; the API and modeling code live beside it so the project is easy to review as both a product and an engineering artifact.

## Next production steps

Replace the sample generator with a warehouse ingestion job, track experiments in MLflow, add a rolling backtest job, persist forecasts in PostgreSQL, and deploy the API behind an authenticated gateway.
