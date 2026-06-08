from aws_cdk import (
    Stack,
    Duration,
    aws_glue as glue,
    aws_s3 as s3,
    aws_lambda as _lambda,
    aws_events as events,
    aws_events_targets as targets,
    aws_iam as iam,
)
from constructs import Construct


class ProcessingStack(Stack):
    """Glue Catalog + Glue Jobs for raw->silver->gold transforms.

    Lambda + EventBridge schedule weather/batch ingest and trigger data-quality checks.

    Maps to RFP R3 (automation), R6 (data quality monitoring).
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        env_name: str,
        raw_bucket: s3.IBucket,
        silver_bucket: s3.IBucket,
        gold_bucket: s3.IBucket,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.database = glue.CfnDatabase(
            self,
            "GlueDatabase",
            catalog_id=self.account,
            database_input=glue.CfnDatabase.DatabaseInputProperty(name=f"nfl_{env_name}"),
        )

        glue_role = iam.Role(
            self,
            "GlueJobRole",
            assumed_by=iam.ServicePrincipal("glue.amazonaws.com"),
            managed_policies=[iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSGlueServiceRole")],
        )
        for b in (raw_bucket, silver_bucket, gold_bucket):
            b.grant_read_write(glue_role)

        # Data quality check Lambda — runs after each Firehose flush via S3 event
        self.dq_lambda = _lambda.Function(
            self,
            "DataQualityFn",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="data_quality_lambda.handler",
            code=_lambda.Code.from_asset("../pipelines/processing"),
            timeout=Duration.minutes(5),
            memory_size=512,
            environment={
                "RAW_BUCKET": raw_bucket.bucket_name,
                "ALERT_TOPIC": "",  # TODO: wire SNS topic
            },
        )
        raw_bucket.grant_read(self.dq_lambda)

        # Scheduled weather ingest (hourly)
        weather_fn = _lambda.Function(
            self,
            "WeatherIngestFn",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="weather_api_ingest.handler",
            code=_lambda.Code.from_asset("../pipelines/ingestion"),
            timeout=Duration.minutes(2),
            environment={"RAW_BUCKET": raw_bucket.bucket_name},
        )
        raw_bucket.grant_write(weather_fn)

        events.Rule(
            self,
            "WeatherSchedule",
            schedule=events.Schedule.rate(Duration.hours(1)),
            targets=[targets.LambdaFunction(weather_fn)],
        )
