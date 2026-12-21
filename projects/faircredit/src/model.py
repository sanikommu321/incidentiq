"""Explainable credit-risk modeling primitives.

This module keeps protected-group fields out of the model features while
retaining them for post-hoc fairness monitoring.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["income", "debt_ratio", "credit_history_years", "prior_delinquencies"]


def train_model(frame: pd.DataFrame) -> object:
    missing = set(FEATURES + ["defaulted"]).difference(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, class_weight="balanced", random_state=42))
    model.fit(frame[FEATURES], frame["defaulted"])
    return model


def evaluate(model: object, frame: pd.DataFrame) -> dict[str, float]:
    probabilities = model.predict_proba(frame[FEATURES])[:, 1]
    return {"roc_auc": round(float(roc_auc_score(frame["defaulted"], probabilities)), 4), "mean_predicted_risk": round(float(probabilities.mean()), 4)}


def fairness_report(model: object, frame: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame:
    probabilities = model.predict_proba(frame[FEATURES])[:, 1]
    predicted = probabilities >= threshold
    rows = []
    for group, subset in frame.assign(predicted=predicted).groupby("group"):
        actual_positive = subset["defaulted"].eq(1)
        true_positive = ((subset["predicted"]) & actual_positive).sum()
        rows.append({"group": group, "selection_rate": round(float(subset["predicted"].mean()), 4), "tpr": round(float(true_positive / max(actual_positive.sum(), 1)), 4), "count": int(len(subset))})
    return pd.DataFrame(rows).sort_values("group").reset_index(drop=True)


def make_demo_data(rows: int = 240, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    frame = pd.DataFrame({"income": rng.normal(72000, 18000, rows).clip(25000), "debt_ratio": rng.beta(2, 7, rows), "credit_history_years": rng.integers(1, 25, rows), "prior_delinquencies": rng.poisson(0.6, rows), "group": rng.choice(["A", "B", "C"], rows)})
    logit = -2.4 - frame.income / 140000 + frame.debt_ratio * 4 - frame.credit_history_years / 18 + frame.prior_delinquencies * 0.65
    frame["defaulted"] = (rng.random(rows) < (1 / (1 + np.exp(-logit)))).astype(int)
    return frame
