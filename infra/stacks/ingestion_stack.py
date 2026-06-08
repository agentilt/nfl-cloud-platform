from aws_cdk import (
    Stack,
    Duration,
    aws_kinesis as kinesis,
    aws_kinesisfirehose as firehose,
    aws_s3 as s3,
    aws_iam as iam,
)
from constructs import Construct


class IngestionStack(Stack):
    """Real-time NGS sensor ingestion (Kinesis -> Firehose -> S3 raw).

    Batch ingestion (weather, stadium FTP) handled by EventBridge-scheduled
    Lambdas defined in the ProcessingStack.

    Maps to RFP R1 (real-time sync), R3 (automation).
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        env_name: str,
        raw_bucket: s3.IBucket,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.ngs_stream = kinesis.Stream(
            self,
            "NgsStream",
            stream_name=f"nfl-{env_name}-ngs",
            stream_mode=kinesis.StreamMode.ON_DEMAND,
            retention_period=Duration.hours(24),
        )

        firehose_role = iam.Role(
            self,
            "FirehoseRole",
            assumed_by=iam.ServicePrincipal("firehose.amazonaws.com"),
        )
        raw_bucket.grant_write(firehose_role)
        self.ngs_stream.grant_read(firehose_role)

        firehose.CfnDeliveryStream(
            self,
            "NgsToRaw",
            delivery_stream_type="KinesisStreamAsSource",
            kinesis_stream_source_configuration=firehose.CfnDeliveryStream.KinesisStreamSourceConfigurationProperty(
                kinesis_stream_arn=self.ngs_stream.stream_arn,
                role_arn=firehose_role.role_arn,
            ),
            extended_s3_destination_configuration=firehose.CfnDeliveryStream.ExtendedS3DestinationConfigurationProperty(
                bucket_arn=raw_bucket.bucket_arn,
                role_arn=firehose_role.role_arn,
                prefix="ngs/year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/",
                error_output_prefix="ngs-errors/",
                buffering_hints=firehose.CfnDeliveryStream.BufferingHintsProperty(
                    interval_in_seconds=60,
                    size_in_m_bs=64,
                ),
                compression_format="GZIP",
            ),
        )
