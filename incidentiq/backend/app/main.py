"""IncidentIQ MVP backend: safe ingestion, deterministic detection, and evidence-grounded analysis."""

from __future__ import annotations

import csv
import io
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Annotated, Any
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

app = FastAPI(title="IncidentIQ API", version="0.1.0")
MAX_UPLOAD_BYTES = 2_000_000
LOGS: list[dict[str, Any]] = []
INCIDENTS: dict[str, dict[str, Any]] = {}

RUNBOOKS = {
    "database": {"title": "Database connection failures", "steps": ["Check connection-pool saturation", "Compare database health and connection limits", "Verify recent deploy or credential rotation"]},
    "memory": {"title": "Linux memory exhaustion", "steps": ["Inspect container memory pressure", "Capture heap or process summary", "Scale or roll back only after human approval"]},
    "http": {"title": "HTTP 500 / 503 response guide", "steps": ["Group errors by route and upstream", "Check dependency latency and recent releases", "Verify recovery with a controlled request"]},
}


class Analysis(BaseModel):
    summary: str
    confirmed_facts: list[str]
    hypotheses: list[str]
    evidence_log_ids: list[str]
    runbooks: list[dict[str, Any]]
    limitations: list[str]


class RemediationApproval(BaseModel):
    approved: bool = Field(description="Records human approval only; it never executes a command")
    reviewer: str = Field(min_length=2)


def parse_line(line: str, source: str, line_number: int) -> dict[str, Any] | None:
    line = line.strip()
    if not line:
        return None
    payload: dict[str, Any]
    try:
        payload = json.loads(line) if line.startswith("{") else {"message": line}
    except json.JSONDecodeError:
        payload = {"message": line}
    message = str(payload.get("message", payload.get("msg", line)))
    level = str(payload.get("level", payload.get("severity", "INFO"))).upper()
    service = str(payload.get("service", payload.get("logger", "unknown")))
    return {"id": f"log_{uuid4().hex[:10]}", "source": source, "line": line_number, "timestamp": payload.get("timestamp") or datetime.now(timezone.utc).isoformat(), "level": level, "service": service, "message": message}


def parse_upload(content: bytes, filename: str) -> list[dict[str, Any]]:
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Upload exceeds the 2 MB safety limit")
    text = content.decode("utf-8", errors="replace")
    if filename.lower().endswith(".csv"):
        rows = csv.DictReader(io.StringIO(text))
        return [parse_line(json.dumps(row), filename, index) for index, row in enumerate(rows, start=2) if parse_line(json.dumps(row), filename, index)]
    return [record for index, line in enumerate(text.splitlines(), start=1) if (record := parse_line(line, filename, index))]


def detect_incidents(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rules = [("database", re.compile(r"connection pool|database connection|sqlstate|postgres", re.I), "P1"), ("memory", re.compile(r"out of memory|oom|memory pressure|heap exhausted", re.I), "P1"), ("http", re.compile(r"\b5\d\d\b|http 500|http 503|internal server error", re.I), "P2")]
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        for kind, pattern, severity in rules:
            if pattern.search(record["message"]):
                grouped[(kind, record["service"])].append(record)
    incidents = []
    for (kind, service), evidence in grouped.items():
        incident = {"id": f"INC-{uuid4().hex[:6].upper()}", "kind": kind, "service": service, "severity": "P1" if len(evidence) >= 3 else next(item[2] for item in rules if item[0] == kind), "status": "open", "title": f"{kind.title()} signal on {service}", "reason": f"Deterministic rule matched {len(evidence)} log record(s)", "evidence_ids": [item["id"] for item in evidence]}
        incidents.append(incident)
    return incidents


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "incidentiq"}


@app.post("/ingest")
async def ingest(file: Annotated[UploadFile, File(description="JSONL, CSV, or plain-text logs")]) -> dict[str, Any]:
    records = parse_upload(await file.read(), file.filename or "upload.log")
    LOGS.extend(records)
    created = detect_incidents(records)
    for incident in created:
        INCIDENTS[incident["id"]] = incident
    return {"filename": file.filename, "records_ingested": len(records), "incidents_created": created, "parsing_errors": 0}


@app.get("/incidents")
def list_incidents() -> list[dict[str, Any]]:
    return list(INCIDENTS.values())


@app.get("/incidents/{incident_id}")
def get_incident(incident_id: str) -> dict[str, Any]:
    incident = INCIDENTS.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@app.post("/incidents/{incident_id}/analyze", response_model=Analysis)
def analyze_incident(incident_id: str) -> Analysis:
    incident = INCIDENTS.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    evidence = [record for record in LOGS if record["id"] in incident["evidence_ids"]]
    counts = Counter(record["level"] for record in evidence)
    runbook = RUNBOOKS.get(incident["kind"])
    return Analysis(summary=f"{incident['title']} has {len(evidence)} matched evidence record(s).", confirmed_facts=[incident["reason"], f"Affected service: {incident['service']}", f"Severity assigned by deterministic rule: {incident['severity']}", f"Levels observed: {dict(counts)}"], hypotheses=[f"The {incident['kind']} signal may be related to a recent dependency, capacity, or deployment change."], evidence_log_ids=incident["evidence_ids"], runbooks=[runbook] if runbook else [], limitations=["This MVP does not prove root cause.", "No remediation command is executed; human approval is required."])


@app.post("/incidents/{incident_id}/remediation-approval")
def record_approval(incident_id: str, approval: RemediationApproval) -> dict[str, Any]:
    if incident_id not in INCIDENTS:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {"incident_id": incident_id, "approved": approval.approved, "reviewer": approval.reviewer, "executed": False, "message": "Approval recorded; no operational command was executed."}
