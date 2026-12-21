"""Generate deterministic retail demand data for local demos and tests."""

from pathlib import Path

import numpy as np
import pandas as pd


def build(days: int = 180, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2024-01-01", periods=days, freq="D")
    rows: list[dict[str, object]] = []
    products = {"SNK-104": 46, "JKT-220": 25, "BOT-091": 32}
    for sku, base in products.items():
        for i, date in enumerate(dates):
            weekly = 1 + 0.18 * np.sin((date.dayofweek / 7) * 2 * np.pi)
            trend = 1 + i * 0.0015
            promotion = 1.25 if i % 28 in (5, 6, 7) else 1.0
            units = max(1, int(round(base * weekly * trend * promotion + rng.normal(0, 3))))
            rows.append({"date": date, "sku": sku, "units": units})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    output = Path(__file__).parents[1] / "data" / "sample_demand.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    build().to_csv(output, index=False)
    print(f"wrote {output}")
