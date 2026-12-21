# FairCredit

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
