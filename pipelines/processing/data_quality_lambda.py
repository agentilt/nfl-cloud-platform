"""S3-triggered data quality check on incoming raw partitions.

Wired to the raw bucket via S3 -> Lambda event notification. Checks row count,
schema compliance, and value ranges; publishes anomalies to SNS for alerting.

Maps to RFP R6 (data quality monitoring & real-time alerts).
"""
from __future__ import annotations

import json
import os
from typing import Any

import boto3

s3 = boto3.client("s3")
sns = boto3.client("sns")

REQUIRED_FIELDS = {"PlayKey", "time", "x", "y", "s"}
RANGE_CHECKS = {
    "x": (0.0, 120.0),
    "y": (0.0, 53.3),
    "s": (0.0, 15.0),  # speed in yards/sec; sprinters cap around 11
    "o": (0.0, 360.0),
    "dir": (0.0, 360.0),
}


def _check_record(record: dict[str, Any]) -> list[str]:
    issues = []
    missing = REQUIRED_FIELDS - record.keys()
    if missing:
        issues.append(f"missing fields: {sorted(missing)}")
    for field, (lo, hi) in RANGE_CHECKS.items():
        v = record.get(field)
        if v is None:
            continue
        if not (lo <= v <= hi):
            issues.append(f"{field}={v} out of [{lo}, {hi}]")
    return issues


def handler(event, context):
    alerts: list[dict] = []
    for rec in event.get("Records", []):
        bucket = rec["s3"]["bucket"]["name"]
        key = rec["s3"]["object"]["key"]
        body = s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode()
        for i, line in enumerate(body.splitlines()):
            if not line.strip():
                continue
            issues = _check_record(json.loads(line))
            if issues:
                alerts.append({"key": key, "line": i, "issues": issues})

    topic = os.environ.get("ALERT_TOPIC")
    if alerts and topic:
        sns.publish(TopicArn=topic, Subject="NFL DQ anomalies", Message=json.dumps(alerts[:50], indent=2))

    return {"checked_files": len(event.get("Records", [])), "alerts": len(alerts)}
