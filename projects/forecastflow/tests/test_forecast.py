from pathlib import Path

import numpy as np
import pandas as pd

from src.forecastflow import evaluate, make_features, seasonal_naive


def frame() -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=21, freq="D")
    return pd.DataFrame({"date": dates, "sku": "SKU-1", "units": np.arange(21) + 10})


def test_features_create_lags_without_future_leakage():
    features = make_features(frame())
    first = features.iloc[0]
    assert first["lag_1"] == 16
    assert first["lag_7"] == 10
    assert first["rolling_7"] == 13


def test_seasonal_naive_repeats_last_week():
    predictions = seasonal_naive(frame(), horizon=14)
    assert predictions.tolist() == [24, 25, 26, 27, 28, 29, 30, 24, 25, 26, 27, 28, 29, 30]


def test_metrics_are_positive_and_wape_is_bounded():
    metrics = evaluate(np.array([10, 20, 30]), np.array([12, 18, 31]))
    assert metrics.mae > 0
    assert metrics.rmse >= metrics.mae
    assert 0 <= metrics.wape <= 1
