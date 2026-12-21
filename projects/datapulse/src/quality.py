"""Small, testable data-quality checks for event pipelines."""

from __future__ import annotations

from dataclasses import dataclass, asdict

import pandas as pd


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    observed: float | int | str
    threshold: float | int | str
    severity: str

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def run_quality_checks(frame: pd.DataFrame, required_columns: list[str], max_null_rate: float = 0.02) -> list[CheckResult]:
    results: list[CheckResult] = []
    missing = sorted(set(required_columns).difference(frame.columns))
    results.append(CheckResult("required_columns", not missing, ",".join(missing) or "none", "none", "critical" if missing else "info"))
    null_rate = float(frame.isna().mean().max()) if len(frame.columns) else 0.0
    results.append(CheckResult("null_rate", null_rate <= max_null_rate, round(null_rate, 4), max_null_rate, "high" if null_rate > max_null_rate else "info"))
    duplicate_rate = float(frame.duplicated().mean()) if len(frame) else 0.0
    results.append(CheckResult("duplicate_rate", duplicate_rate == 0, round(duplicate_rate, 4), 0, "medium" if duplicate_rate else "info"))
    return results


def quality_score(results: list[CheckResult]) -> float:
    if not results:
        return 1.0
    return round(sum(result.passed for result in results) / len(results), 4)
