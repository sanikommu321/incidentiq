# IncidentIQ

IncidentIQ is an evidence-first production incident intelligence control room. This local prototype demonstrates the intended recruiter-facing product surface for incident triage, log evidence, runbook retrieval, and reliability analytics.

## Included in this build

- Responsive control-room dashboard with dark navigation and light operational canvas.
- Overview metrics for active incidents, MTTR, ingest volume, and AI resolution rate.
- Incident command view with severity, status, and service context.
- Log explorer with searchable normalized evidence rows.
- Knowledge base view with runbook/chunk/relevance signals.
- Analytics view with MTTR, coverage, recurrence, and service distribution visuals.
- Safe client-side ingestion feedback: uploaded files are only acknowledged in the UI and are never executed.

## Run locally

Open `index.html` in a browser. The project is intentionally dependency-free for this prototype so the interaction surface can be reviewed without credentials, a database, or an external model provider.

## Production follow-through

The next backend slice would connect the existing UI contracts to FastAPI endpoints for multipart log ingestion, deterministic rules, PostgreSQL/pgvector retrieval, and structured model analysis. Any remediation action should remain approval-gated.

## Data science portfolio extensions

- [ForecastFlow source](projects/forecastflow/index.html) — demand forecasting and inventory optimization. **[Open live demo](https://sanikommu321.github.io/incidentiq/projects/forecastflow/)**
- [FairCredit source](projects/faircredit/index.html) — explainable credit risk and fairness monitoring. **[Open live demo](https://sanikommu321.github.io/incidentiq/projects/faircredit/)**
- [DataPulse source](projects/datapulse/index.html) — data quality and pipeline observability. **[Open live demo](https://sanikommu321.github.io/incidentiq/projects/datapulse/)**
- [CMS Claims Analytics](https://github.com/sanikommu321/cms-claims-analytics) — real public CMS Medicare utilization/payment data, aggregate provider analysis, reproducible findings, and responsible-use guardrails.

## Data disclosure

ForecastFlow, FairCredit, DataPulse, and the IncidentIQ demo use synthetic or deterministic sample data. CMS Claims Analytics is a separate public repository built from a real public CMS release; the raw dataset is downloaded separately from the official CMS source because releases and schemas can change.

## Backend services

- [IncidentIQ backend](incidentiq/backend/README.md) — safe log ingestion, deterministic detection, evidence-grounded analysis, runbook citations, and human-gated remediation records.
