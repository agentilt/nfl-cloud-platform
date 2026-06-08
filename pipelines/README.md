# Pipelines

Data pipeline code for the NFL cloud platform.

## Layout

```
pipelines/
├── ingestion/
│   ├── ngs_stream_producer.py       Simulates NGS sensors emitting to Kinesis
│   └── weather_api_ingest.py        Lambda: hourly weather pull → S3 raw
├── processing/
│   ├── playertrack_etl.py           Glue PySpark job: raw NGS → silver Parquet
│   └── data_quality_lambda.py       S3-event-triggered DQ checks
└── ml/
    └── injury_prediction.py         SageMaker training entrypoint (placeholder)
```

## Local dev

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Set AWS creds (`aws configure` or `AWS_PROFILE`) before running anything that hits real services.
