"""Small, deterministic data-quality checks for streaming pipeline events."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class QualityResult:
    passed: bool
    score: float
    issues: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        return {"passed": self.passed, "score": round(self.score, 4), "issues": list(self.issues)}


def validate_events(frame: pd.DataFrame, required: tuple[str, ...] = ("event_id", "event_type", "event_time", "amount")) -> QualityResult:
    issues: list[str] = []
    missing_columns = sorted(set(required).difference(frame.columns))
    if missing_columns:
        issues.append(f"missing_columns:{','.join(missing_columns)}")
        return QualityResult(False, 0.0, tuple(issues))
    if frame.empty:
        return QualityResult(False, 0.0, ("empty_batch",))
    null_rate = float(frame[list(required)].isna().mean().mean())
    duplicate_rate = float(frame["event_id"].duplicated().mean())
    if null_rate > 0.01:
        issues.append(f"null_rate:{null_rate:.3f}")
    if duplicate_rate > 0.005:
        issues.append(f"duplicate_rate:{duplicate_rate:.3f}")
    if (pd.to_numeric(frame["amount"], errors="coerce") < 0).any():
        issues.append("negative_amount")
    score = max(0.0, 1.0 - null_rate - duplicate_rate - (0.1 if "negative_amount" in issues else 0.0))
    return QualityResult(not issues, score, tuple(issues))


def detect_schema_drift(frame: pd.DataFrame, expected_columns: tuple[str, ...]) -> list[str]:
    actual = set(frame.columns)
    expected = set(expected_columns)
    return [f"missing_column:{column}" for column in sorted(expected - actual)] + [f"unexpected_column:{column}" for column in sorted(actual - expected)]
