# FairCredit

> **Synthetic data demo.** Applicant data is deterministic and generated locally for reproducibility; metrics are demonstration outputs, not production credit-portfolio evidence.

FairCredit is now backed by a reproducible responsible-ML core in `src/model.py`.

## Model slice

- Generates deterministic synthetic applicant data for local reproducibility.
- Trains a calibrated logistic-regression risk model.
- Reports AUC and Brier score rather than accuracy alone.
- Computes group selection rate and true-positive rate for governance review; TPR is the share of actual defaults correctly identified as defaults.
- Includes tests for model quality and fairness-report shape.

```bash
cd projects/faircredit
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
```

Run the scoring service with `uvicorn api:app --reload`; it exposes `GET /health` and a validated `POST /score` endpoint. The service returns a risk probability and a review band, never an automatic approval or denial.

FairCredit is a reproducible credit-risk modeling project focused on explainability and governance—not an HTML-only mockup.

## What is implemented

- Synthetic applicant data generator with a documented seed.
- Logistic-regression risk model with standardized numeric features.
- Protected-group field excluded from model training.
- ROC-AUC and mean-risk evaluation.
- Group-level selection-rate and true-positive-rate report.
- Tests for feature boundaries and metric validity.

## Run

```bash
cd projects/faircredit
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=. pytest
```

The browser view in `index.html` is a product surface for the same workflow. The next extension is adding SHAP explanations, calibration curves, a model card, and a threshold review endpoint.
