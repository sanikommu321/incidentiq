"""Reproducible credit-risk training and fairness metrics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


FEATURES = ["income", "debt_ratio", "credit_history_years", "late_payments"]


@dataclass(frozen=True)
class ModelMetrics:
    auc: float
    brier: float

    def as_dict(self) -> dict[str, float]:
        return {"auc": round(self.auc, 4), "brier": round(self.brier, 4)}


def make_applicants(n: int = 1200, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    income = rng.normal(72_000, 22_000, n).clip(25_000, 180_000)
    debt_ratio = rng.beta(2.2, 6, n).clip(0.02, 0.85)
    history = rng.normal(8, 4, n).clip(0.5, 30)
    late = rng.poisson(1.2, n).clip(0, 10)
    group = rng.choice(["A", "B", "C"], size=n, p=[0.45, 0.35, 0.20])
    logit = -1.8 - income / 125_000 + debt_ratio * 3.4 - history / 24 + late * 0.35
    probability = 1 / (1 + np.exp(-logit))
    default = rng.binomial(1, probability)
    return pd.DataFrame({"income": income, "debt_ratio": debt_ratio, "credit_history_years": history, "late_payments": late, "group": group, "default": default})


def train_model(frame: pd.DataFrame) -> CalibratedClassifierCV:
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, random_state=42))
    calibrated = CalibratedClassifierCV(model, method="sigmoid", cv=5)
    calibrated.fit(frame[FEATURES], frame["default"])
    return calibrated


def evaluate(model: CalibratedClassifierCV, frame: pd.DataFrame) -> ModelMetrics:
    probability = model.predict_proba(frame[FEATURES])[:, 1]
    return ModelMetrics(auc=float(roc_auc_score(frame["default"], probability)), brier=float(brier_score_loss(frame["default"], probability)))


def fairness_report(model: CalibratedClassifierCV, frame: pd.DataFrame, threshold: float = 0.35) -> pd.DataFrame:
    probability = model.predict_proba(frame[FEATURES])[:, 1]
    predicted_default = probability >= threshold
    rows = []
    for group, subset in frame.assign(predicted_default=predicted_default).groupby("group"):
        actual_positive = subset["default"] == 1
        predicted_positive = subset["predicted_default"]
        rows.append({"group": group, "selection_rate": float((~predicted_positive).mean()), "tpr": float((~predicted_positive[actual_positive]).mean()) if actual_positive.any() else 0.0, "count": int(len(subset))})
    return pd.DataFrame(rows).sort_values("group").reset_index(drop=True)
