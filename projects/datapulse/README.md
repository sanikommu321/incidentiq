# DataPulse

DataPulse is a reproducible data-quality and pipeline-observability project. It turns common streaming-pipeline failure modes into explicit, testable checks rather than presenting a dashboard alone.

## What is implemented

- Required-column contract validation.
- Null-rate monitoring with configurable thresholds.
- Duplicate-event detection.
- Severity classification for failed checks.
- Aggregate quality score.
- Pytest coverage for failure and healthy paths.

## Run

```bash
cd projects/datapulse
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=. pytest
```

The browser view in `index.html` is the operational dashboard for these checks. The next extension is wiring the checks to Kafka/Redpanda events, persisting results in a warehouse, and adding lineage metadata.
