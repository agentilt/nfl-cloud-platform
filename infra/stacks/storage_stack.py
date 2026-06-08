from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,
    aws_s3 as s3,
    aws_kms as kms,
)
from constructs import Construct


class StorageStack(Stack):
    """S3 medallion buckets (raw/silver/gold) + archive with lifecycle to Glacier.

    Maps to RFP R4 (encryption), R5 (cost via tiering), R7 (sustainability via Glacier).
    """

    def __init__(self, scope: Construct, construct_id: str, *, env_name: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.kms_key = kms.Key(
            self,
            "DataKey",
            enable_key_rotation=True,
            alias=f"alias/nfl-{env_name}-data",
        )

        common_props = dict(
            encryption=s3.BucketEncryption.KMS,
            encryption_key=self.kms_key,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            enforce_ssl=True,
            versioned=True,
            removal_policy=RemovalPolicy.RETAIN if env_name == "prod" else RemovalPolicy.DESTROY,
            auto_delete_objects=env_name != "prod",
        )

        self.raw_bucket = s3.Bucket(self, "RawBucket", bucket_name=f"nfl-{env_name}-raw", **common_props)
        self.silver_bucket = s3.Bucket(self, "SilverBucket", bucket_name=f"nfl-{env_name}-silver", **common_props)
        self.gold_bucket = s3.Bucket(self, "GoldBucket", bucket_name=f"nfl-{env_name}-gold", **common_props)

        self.archive_bucket = s3.Bucket(
            self,
            "ArchiveBucket",
            bucket_name=f"nfl-{env_name}-archive",
            lifecycle_rules=[
                s3.LifecycleRule(
                    transitions=[
                        s3.Transition(storage_class=s3.StorageClass.INFREQUENT_ACCESS, transition_after=Duration.days(90)),
                        s3.Transition(storage_class=s3.StorageClass.GLACIER, transition_after=Duration.days(365)),
                        s3.Transition(storage_class=s3.StorageClass.DEEP_ARCHIVE, transition_after=Duration.days(5 * 365)),
                    ],
                )
            ],
            **common_props,
        )
