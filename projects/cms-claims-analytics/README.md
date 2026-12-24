# CMS Claims Analytics

An insurance-oriented analytics project using a real public CMS Medicare Physician & Other Practitioners dataset.

## Why this project matters

The dataset contains publicly reported Medicare utilization, submitted-charge, and payment information organized around NPI, HCPCS procedure code, and geography. This project demonstrates a practical workflow for:

- validating a large public healthcare dataset before analysis;
- measuring provider-level utilization and payment patterns;
- identifying high-cost or unusual procedure patterns for analyst review;
- documenting limitations so aggregate claims analytics is not mistaken for patient-level risk prediction.

## Data source

Download the current release from the official CMS page:

[Medicare Physician & Other Practitioners](https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners)

The project does not commit the CMS file to GitHub. CMS releases can change in size and schema; the download step is intentionally explicit and reproducible.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python analysis.py --input /path/to/cms_provider_utilization.csv --output outputs/provider_summary.csv
```

The script discovers common CMS column-name variants, validates required measures, and produces an aggregate provider summary with service volume, submitted charges, Medicare payments, and payment per service.

## Responsible-use note

This is public, aggregate provider-utilization data. It is not patient-level claims data, does not establish fraud, and should not be used to make decisions about an individual without domain review. Outlier flags are analyst triage signals, not conclusions.

## Portfolio data disclosure

Unlike the other prototype dashboards in this portfolio, this project is designed around a real public CMS dataset. The code remains useful if a refreshed CMS release changes column names because the loader validates and reports the mapping it uses.
