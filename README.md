# IncidentIQ — Data Science & ML Engineering Portfolio

[![Live portfolio](https://img.shields.io/badge/Live%20portfolio-GitHub%20Pages-0e8f68?style=for-the-badge)](https://sanikommu321.github.io/incidentiq/)
[![Python tests](https://img.shields.io/github/actions/workflow/status/sanikommu321/incidentiq/python-tests.yml?branch=main&label=Python%20tests&style=for-the-badge)](https://github.com/sanikommu321/incidentiq/actions)
[![License](https://img.shields.io/github/license/sanikommu321/incidentiq?style=for-the-badge)](LICENSE)

IncidentIQ is a recruiter-facing portfolio that combines a production-operations control room with three reproducible data-science projects. The visual dashboards make the workflows easy to understand; the Python packages, APIs, data checks, and tests make the engineering work inspectable.

**Live portfolio:** [sanikommu321.github.io/incidentiq](https://sanikommu321.github.io/incidentiq/)

## What this portfolio demonstrates

- Applied machine learning: forecasting, feature engineering, baselines, evaluation, and inference APIs.
- Responsible AI: risk modeling, group-level fairness metrics, and governance-oriented documentation.
- Data engineering: data contracts, null-rate monitoring, duplicate detection, severity classification, and quality scoring.
- Production thinking: reproducibility, tests, explicit limitations, deployment workflow, and a path from prototype to service.

## Featured projects

| Project | Problem | Engineering evidence | Live demo |
| --- | --- | --- | --- |
| [ForecastFlow](projects/forecastflow/README.md) | Forecast retail demand and support replenishment decisions. | Leakage-safe lag features, seasonal-naive baseline, gradient boosting, MAE/RMSE/WAPE, FastAPI endpoint, tests. | [Open dashboard](https://sanikommu321.github.io/incidentiq/projects/forecastflow/) |
| [FairCredit](projects/faircredit/README.md) | Build a credit-risk workflow that can be evaluated and explained. | Reproducible synthetic data, logistic regression, ROC-AUC, protected-group exclusion, selection-rate/TPR audit, tests. | [Open dashboard](https://sanikommu321.github.io/incidentiq/projects/faircredit/) |
| [DataPulse](projects/datapulse/README.md) | Detect data-quality failures before they reach downstream consumers. | Required-column contracts, null thresholds, duplicate detection, severity classification, aggregate score, tests. | [Open dashboard](https://sanikommu321.github.io/incidentiq/projects/datapulse/) |
| IncidentIQ | Triage production incidents using evidence and operational context. | Incident command surface, searchable evidence, runbook retrieval concept, reliability analytics, safe client-side ingestion. | [Open dashboard](https://sanikommu321.github.io/incidentiq/) |

## Repository map

```text
incidentiq/
├── index.html                         # portfolio landing page
├── app.js / styles.css                # IncidentIQ control-room UI
├── projects/
│   ├── forecastflow/
│   │   ├── src/                       # model and feature pipeline
│   │   ├── api.py                     # FastAPI inference surface
│   │   ├── scripts/                   # deterministic sample-data generation
│   │   └── tests/
│   ├── faircredit/
│   │   ├── src/                       # model, evaluation, fairness report
│   │   └── tests/
│   └── datapulse/
│       ├── src/                       # reusable data-quality checks
│       └── tests/
└── .github/workflows/                 # Pages deployment and Python CI
```

## Run the projects locally

Each project is independently runnable:

```bash
cd projects/forecastflow
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_sample_data.py
pytest
uvicorn api:app --reload
```

For FairCredit and DataPulse:

```bash
cd projects/faircredit   # or projects/datapulse
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=. pytest
```

Open the corresponding `index.html` to view the product surface. The dashboard data is illustrative; the Python packages are the reproducible engineering artifacts.

## Quality and deployment

- Python tests run through GitHub Actions for all three projects.
- GitHub Pages deploys the portfolio from `main`.
- Dependencies are pinned in each project’s `requirements.txt`.
- Scope is intentionally transparent: sample data is synthetic, and production credentials or customer data are not included.

## Roadmap

1. Add rolling backtests and MLflow experiment tracking to ForecastFlow.
2. Add calibration curves, model cards, and threshold review to FairCredit.
3. Add Kafka/Redpanda ingestion, lineage metadata, and warehouse persistence to DataPulse.
4. Connect IncidentIQ to FastAPI, PostgreSQL/pgvector, and approval-gated remediation workflows.

## About

This repository is designed to show how data science becomes a reliable product: clear business questions, measurable model behavior, tested code, and an operational interface.

[Project details](projects/README.md) · [Live portfolio](https://sanikommu321.github.io/incidentiq/)

The ForecastFlow, FairCredit, and DataPulse demos include interactive navigation and action feedback.
