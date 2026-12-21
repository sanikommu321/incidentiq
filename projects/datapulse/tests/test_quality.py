import pandas as pd

from src.quality import quality_score, run_quality_checks


def test_quality_checks_detect_nulls_and_duplicates():
    frame = pd.DataFrame({"event_id": [1, 1, 2], "value": [10, None, 20]})
    results = run_quality_checks(frame, ["event_id", "value"], max_null_rate=0.1)
    assert results[0].passed
    assert not results[1].passed
    assert not results[2].passed
    assert quality_score(results) == 1 / 3


def test_missing_required_columns_is_critical():
    results = run_quality_checks(pd.DataFrame({"event_id": [1]}), ["event_id", "event_time"])
    assert not results[0].passed
    assert results[0].severity == "critical"
