"""Reproducible demand forecasting primitives used by the API and tests.

The baseline intentionally stays transparent: a seasonal-naive forecast is
hard to beat in many retail settings and gives the ML model an honest bar.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


FEATURES = ["lag_1", "lag_7", "rolling_7", "dow", "trend"]


@dataclass(frozen=True)
class ForecastMetrics:
    mae: float
    rmse: float
    wape: float

    def as_dict(self) -> dict[str, float]:
        return {"mae": round(self.mae, 3), "rmse": round(self.rmse, 3), "wape": round(self.wape, 4)}


def load_demand(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path, parse_dates=["date"])
    required = {"date", "sku", "units"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    return frame.sort_values(["sku", "date"]).reset_index(drop=True)


def make_features(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy().sort_values(["sku", "date"])
    grouped = result.groupby("sku", group_keys=False)["units"]
    result["lag_1"] = grouped.shift(1)
    result["lag_7"] = grouped.shift(7)
    result["rolling_7"] = grouped.transform(lambda s: s.shift(1).rolling(7).mean())
    result["dow"] = result["date"].dt.dayofweek
    result["trend"] = result.groupby("sku").cumcount()
    return result.dropna(subset=FEATURES + ["units"]).reset_index(drop=True)


def seasonal_naive(train: pd.DataFrame, horizon: int = 7) -> np.ndarray:
    if len(train) < 7:
        raise ValueError("At least 7 observations are required for a seasonal baseline")
    values = train.sort_values("date")["units"].to_numpy()
    return np.resize(values[-7:], horizon).astype(float)


def train_model(frame: pd.DataFrame) -> HistGradientBoostingRegressor:
    features = make_features(frame)
    model = HistGradientBoostingRegressor(max_iter=160, learning_rate=0.08, max_leaf_nodes=15, random_state=42)
    model.fit(features[FEATURES], features["units"])
    return model


def evaluate(actual: np.ndarray, predicted: np.ndarray) -> ForecastMetrics:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    denominator = max(float(np.abs(actual).sum()), 1.0)
    return ForecastMetrics(
        mae=float(mean_absolute_error(actual, predicted)),
        rmse=float(np.sqrt(mean_squared_error(actual, predicted))),
        wape=float(np.abs(actual - predicted).sum() / denominator),
    )
