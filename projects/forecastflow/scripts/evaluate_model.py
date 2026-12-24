"""Run a time-ordered holdout evaluation for the ForecastFlow model."""

from pathlib import Path

import pandas as pd

from src.forecastflow import FEATURES, evaluate, load_demand, make_features, train_model


def evaluate_latest_week(path: str | Path) -> dict[str, float]:
    frame = load_demand(path)
    features = make_features(frame)
    cutoff = features["date"].max() - pd.Timedelta(days=6)
    train = features[features["date"] < cutoff]
    test = features[features["date"] >= cutoff]
    if train.empty or test.empty:
        raise ValueError("The dataset must contain enough history for a seven-day holdout")
    model = train_model(train[["date", "sku", "units"]])
    predictions = model.predict(test[FEATURES])
    metrics = evaluate(test["units"].to_numpy(), predictions)
    return metrics.as_dict()


if __name__ == "__main__":
    data_path = Path(__file__).parents[1] / "data" / "sample_demand.csv"
    if not data_path.exists():
        from generate_sample_data import build

        data_path.parent.mkdir(parents=True, exist_ok=True)
        build().to_csv(data_path, index=False)
    print(evaluate_latest_week(data_path))
