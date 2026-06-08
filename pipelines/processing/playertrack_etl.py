"""Glue PySpark job: raw NGS frames (JSON) → silver Parquet, partitioned by date.

Run as an AWS Glue 4.0 PySpark job. Reads JSON dropped by Firehose, normalizes
schema, joins to the play-list dimension, writes Parquet + Glue table.
"""
from __future__ import annotations

import sys

from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from pyspark.sql import functions as F


def main() -> None:
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "RAW_BUCKET", "SILVER_BUCKET", "GLUE_DATABASE"])
    sc = SparkContext()
    glue = GlueContext(sc)
    spark = glue.spark_session
    job = Job(glue)
    job.init(args["JOB_NAME"], args)

    raw = spark.read.json(f"s3://{args['RAW_BUCKET']}/ngs/")

    silver = (
        raw.withColumn("date", F.to_date("time"))
        .withColumn("ingested_at", F.current_timestamp())
        .dropDuplicates(["PlayKey", "time"])
        .filter(F.col("x").between(0, 120) & F.col("y").between(0, 53.3))
    )

    (
        silver.write.mode("append")
        .partitionBy("date")
        .format("parquet")
        .option("path", f"s3://{args['SILVER_BUCKET']}/playertrack/")
        .saveAsTable(f"{args['GLUE_DATABASE']}.playertrack_silver")
    )

    job.commit()


if __name__ == "__main__":
    main()
