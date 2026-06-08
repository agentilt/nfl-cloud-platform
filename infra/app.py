#!/usr/bin/env python3
import os
import aws_cdk as cdk

from stacks.storage_stack import StorageStack
from stacks.ingestion_stack import IngestionStack
from stacks.processing_stack import ProcessingStack
from stacks.analytics_stack import AnalyticsStack


app = cdk.App()

env_name = app.node.try_get_context("env") or "dev"
aws_env = cdk.Environment(
    account=os.getenv("CDK_DEFAULT_ACCOUNT"),
    region=os.getenv("CDK_DEFAULT_REGION", "eu-west-1"),
)

prefix = f"Nfl-{env_name}"

storage = StorageStack(app, f"{prefix}-Storage", env=aws_env, env_name=env_name)
ingestion = IngestionStack(app, f"{prefix}-Ingestion", env=aws_env, env_name=env_name, raw_bucket=storage.raw_bucket)
processing = ProcessingStack(
    app,
    f"{prefix}-Processing",
    env=aws_env,
    env_name=env_name,
    raw_bucket=storage.raw_bucket,
    silver_bucket=storage.silver_bucket,
    gold_bucket=storage.gold_bucket,
)
AnalyticsStack(app, f"{prefix}-Analytics", env=aws_env, env_name=env_name, gold_bucket=storage.gold_bucket)

cdk.Tags.of(app).add("project", "nfl-cloud-platform")
cdk.Tags.of(app).add("env", env_name)
cdk.Tags.of(app).add("owner", "data-platform-team")

app.synth()
