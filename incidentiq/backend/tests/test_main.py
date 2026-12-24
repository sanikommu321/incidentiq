from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_ingest_detects_database_signal_and_analysis_is_grounded():
    response = client.post("/ingest", files={"file": ("sample.log", b'{"service":"payments","level":"ERROR","message":"database connection pool exhausted"}\n', "application/jsonl")})
    assert response.status_code == 200
    payload = response.json()
    assert payload["records_ingested"] == 1
    incident_id = payload["incidents_created"][0]["id"]
    analysis = client.post(f"/incidents/{incident_id}/analyze")
    assert analysis.status_code == 200
    assert analysis.json()["evidence_log_ids"]
    assert analysis.json()["runbooks"][0]["title"] == "Database connection failures"


def test_remediation_never_executes_commands():
    response = client.post("/ingest", files={"file": ("sample.log", b"HTTP 503 from api-gateway\n", "text/plain")})
    incident_id = response.json()["incidents_created"][0]["id"]
    approval = client.post(f"/incidents/{incident_id}/remediation-approval", json={"approved": True, "reviewer": "Alex Rivera"})
    assert approval.json()["executed"] is False
