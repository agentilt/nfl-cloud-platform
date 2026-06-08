from aws_cdk import (
    Stack,
    aws_athena as athena,
    aws_s3 as s3,
    aws_redshiftserverless as redshift,
    aws_ec2 as ec2,
)
from constructs import Construct


class AnalyticsStack(Stack):
    """Athena workgroup + Redshift Serverless for analytical workloads.

    Maps to RFP R5 (cost — serverless pay-per-use), Examples section (BI / dashboards).
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        env_name: str,
        gold_bucket: s3.IBucket,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        athena.CfnWorkGroup(
            self,
            "AnalyticsWorkgroup",
            name=f"nfl-{env_name}-analytics",
            work_group_configuration=athena.CfnWorkGroup.WorkGroupConfigurationProperty(
                result_configuration=athena.CfnWorkGroup.ResultConfigurationProperty(
                    output_location=f"s3://{gold_bucket.bucket_name}/athena-results/",
                ),
                enforce_work_group_configuration=True,
                publish_cloud_watch_metrics_enabled=True,
            ),
        )

        vpc = ec2.Vpc(self, "AnalyticsVpc", max_azs=2, nat_gateways=0)

        namespace = redshift.CfnNamespace(
            self,
            "RedshiftNamespace",
            namespace_name=f"nfl-{env_name}",
            db_name="nfl",
            admin_username="admin",
            iam_roles=[],
        )

        redshift.CfnWorkgroup(
            self,
            "RedshiftWorkgroup",
            workgroup_name=f"nfl-{env_name}",
            namespace_name=namespace.namespace_name,
            base_capacity=8,
            subnet_ids=[s.subnet_id for s in vpc.private_subnets or vpc.public_subnets],
            publicly_accessible=False,
        ).add_dependency(namespace)
