# NFL Cloud Data Platform

Reference implementation for the **Data Analytics in the Cloud (MBD-EN2025)** group project — Option A. Companion code to our RFP response for migrating the NFL's on-premises data platform to AWS.

> The course brief states a working solution is **not** required. This repo exists to back the proposal with concrete examples of IaC, data pipelines, and analytics queries that map directly to the RFP requirements.

## What's in here

| Folder | Purpose | RFP requirement coverage |
| --- | --- | --- |
| `infra/` | AWS CDK (Python) stacks defining the target architecture | R2 (envs), R3 (IaC), R4 (security), R7 (sustainability) |
| `pipelines/` | Python code for ingestion, ETL, data quality, ML | R1 (sync), R3 (automation), R6 (data quality) |
| `notebooks/` | Jupyter notebooks for exploratory analysis & PoCs | Examples deliverable section |
| `queries/` | SQL examples (Athena / Redshift) for analytics use cases | Examples deliverable section |

## Architecture at a glance

```
Sources                  Ingestion              Storage (S3 medallion)        Consumption
─────────                ─────────              ──────────────────────         ───────────
NGS sensors (real-time)  → Kinesis Streams   →  raw  → silver → gold     →    Athena / QuickSight
Weather API (batch)      → Lambda / EventBr. →  (Glue Catalog over all)  →    Redshift Serverless
Stadium FTP (batch)      → Transfer Family   →                            →   SageMaker / Bedrock
Media feeds (video)      → MediaConvert      →  archive (Glacier)        →    LLM chatbot
```

Three environments (`dev`, `pre-prod`, `prod`) provisioned via CDK with anonymized prod data flowing to lower envs.

## Quickstart

### Prerequisites
- Python 3.11+
- AWS CLI configured (`aws configure`)
- Node.js 18+ (for CDK CLI)
- `npm i -g aws-cdk`

### Deploy infra (dev)
```bash
cd infra
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cdk bootstrap
cdk deploy --all --context env=dev
```

### Run a pipeline locally
```bash
cd pipelines
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python ingestion/ngs_stream_producer.py --sample data/sample_ngs.json
```

## Repo layout

```
nfl-cloud-platform/
├── infra/                  AWS CDK app (Python)
│   ├── app.py
│   ├── cdk.json
│   ├── requirements.txt
│   └── stacks/
│       ├── storage_stack.py        S3 medallion + Glacier lifecycle
│       ├── ingestion_stack.py      Kinesis, Firehose, EventBridge
│       ├── processing_stack.py     Glue Catalog/Jobs, Lambda
│       └── analytics_stack.py      Athena workgroup, Redshift Serverless
├── pipelines/              Python data pipeline code
│   ├── ingestion/
│   ├── processing/
│   └── ml/
├── notebooks/              Jupyter notebooks
└── queries/                SQL examples
```

## Team

| Member | Role | Focus area |
| --- | --- | --- |
| Agustin Gentil | — | — |
| _TBD_ | — | — |
| _TBD_ | — | — |

## License & GenAI use

Coursework, not redistributed. GenAI usage is acknowledged in the proposal Annex per the course guidelines.
