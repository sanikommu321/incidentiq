"""Aggregate analysis for the public CMS Physician & Other Practitioners file.

The script is intentionally conservative: it produces reviewable aggregates and
never labels a provider as fraudulent or makes patient-level decisions.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


ALIASES = {
    "provider_id": ["Rndrng_NPI", "NPI", "NPI Number", "Provider NPI"],
    "services": ["Tot_Srvcs", "Total Services", "Services", "Number of Services"],
    "submitted": ["Tot_Bene_Day_Srvcs", "Submitted Charge", "Average Submitted Charge"],
    "payments": ["Tot_Mdcr_Pymt_Amt", "Medicare Payment", "Medicare Payments"],
}


def resolve_columns(columns: list[str]) -> dict[str, str]:
    normalized = {str(column).strip().lower(): column for column in columns}
    resolved: dict[str, str] = {}
    for target, candidates in ALIASES.items():
        for candidate in candidates:
            match = normalized.get(candidate.lower())
            if match:
                resolved[target] = match
                break
    missing = sorted(set(ALIASES) - set(resolved))
    if missing:
        raise ValueError(f"Could not map required CMS columns: {missing}. Available columns: {columns}")
    return resolved


def summarize(input_path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(input_path, low_memory=False)
    mapping = resolve_columns(list(frame.columns))
    work = frame.rename(columns={source: target for target, source in mapping.items()})
    for column in ("services", "submitted", "payments"):
        work[column] = pd.to_numeric(work[column], errors="coerce").fillna(0.0)
    work["provider_id"] = work["provider_id"].astype("string")

    summary = (
        work.groupby("provider_id", dropna=True, as_index=False)
        .agg(
            services=("services", "sum"),
            submitted_charges=("submitted", "sum"),
            medicare_payments=("payments", "sum"),
            procedure_rows=("provider_id", "size"),
        )
    )
    summary["payment_per_service"] = np.where(
        summary["services"] > 0,
        summary["medicare_payments"] / summary["services"],
        np.nan,
    )
    return summary.sort_values("medicare_payments", ascending=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Path to a CMS CSV download")
    parser.add_argument("--output", default="outputs/provider_summary.csv")
    args = parser.parse_args()

    result = summarize(args.input)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False)
    print(f"Wrote {len(result):,} provider rows to {output}")


if __name__ == "__main__":
    main()
