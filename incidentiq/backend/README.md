# IncidentIQ Backend

This is the first backend slice for IncidentIQ. It keeps the safety boundary explicit: uploaded content is parsed as inert text, detection is deterministic, analysis distinguishes facts from hypotheses, and remediation approval records a human decision without executing a command.

## Run locally

```bash
cd incidentiq/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `/docs` for the generated API contract.

## Endpoints

- `GET /health`
- `POST /ingest` — JSONL, CSV, or plain-text logs; max 2 MB per upload
- `GET /incidents`
- `GET /incidents/{incident_id}`
- `POST /incidents/{incident_id}/analyze`
- `POST /incidents/{incident_id}/remediation-approval`

The current store is in-memory for a simple demo. The next production step is replacing it with PostgreSQL/SQLAlchemy and adding pgvector-backed runbook retrieval.
