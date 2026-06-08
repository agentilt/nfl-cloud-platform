"""Hourly weather pull. Deployed as a Lambda, scheduled by EventBridge."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone

import boto3
import requests

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
STADIUMS = [
    {"id": "ARI", "lat": 33.5276, "lon": -112.2626},
    {"id": "ATL", "lat": 33.7554, "lon": -84.4008},
    # ... 30 more stadiums in real impl
]

s3 = boto3.client("s3")


def handler(event, context):
    bucket = os.environ["RAW_BUCKET"]
    now = datetime.now(timezone.utc)
    prefix = f"weather/year={now:%Y}/month={now:%m}/day={now:%d}/hour={now:%H}"

    for stadium in STADIUMS:
        resp = requests.get(
            WEATHER_URL,
            params={"latitude": stadium["lat"], "longitude": stadium["lon"], "current_weather": True},
            timeout=10,
        )
        resp.raise_for_status()
        body = {"stadium": stadium["id"], "fetched_at": now.isoformat(), **resp.json()}
        s3.put_object(
            Bucket=bucket,
            Key=f"{prefix}/{stadium['id']}.json",
            Body=json.dumps(body).encode(),
        )
    return {"stadiums": len(STADIUMS), "prefix": prefix}
