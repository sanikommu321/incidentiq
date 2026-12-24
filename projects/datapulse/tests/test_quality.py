import pandas as pd

from src.quality import detect_schema_drift, validate_events


def test_valid_batch_passes():
    frame = pd.DataFrame({"event_id": ["a", "b"], "event_type": ["order", "payment"], "event_time": ["2025-01-01", "2025-01-01"], "amount": [10, 20]})
    result = validate_events(frame)
    assert result.passed is True
    assert result.score == 1.0


def test_duplicate_and_negative_values_fail():
    frame = pd.DataFrame({"event_id": ["a", "a"], "event_type": ["order", "order"], "event_time": ["2025-01-01", "2025-01-01"], "amount": [10, -1]})
    result = validate_events(frame)
    assert result.passed is False
    assert "negative_amount" in result.issues


def test_schema_drift_is_explicit():
    frame = pd.DataFrame({"event_id": [], "new_field": []})
    assert detect_schema_drift(frame, ("event_id", "event_type")) == ["missing_column:event_type", "unexpected_column:new_field"]
