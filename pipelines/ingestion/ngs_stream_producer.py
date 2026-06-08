"""Simulate Next Gen Stats sensor emissions to Kinesis.

Reads a sample JSON file of player-track frames and pushes them to the configured
stream at a rate that mimics the 10Hz sampling of real NGS hardware.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import boto3


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", required=True, help="Path to JSON sample of NGS frames")
    parser.add_argument("--stream", default=os.getenv("NGS_STREAM_NAME", "nfl-dev-ngs"))
    parser.add_argument("--rate-hz", type=float, default=10.0)
    args = parser.parse_args()

    client = boto3.client("kinesis")
    with open(args.sample) as f:
        frames = json.load(f)

    sleep_s = 1.0 / args.rate_hz
    for frame in frames:
        client.put_record(
            StreamName=args.stream,
            Data=json.dumps(frame).encode(),
            PartitionKey=str(frame.get("PlayKey", "unknown")),
        )
        time.sleep(sleep_s)


if __name__ == "__main__":
    main()
