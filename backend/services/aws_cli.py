"""Wrappers around the `aws` CLI, invoked via subprocess with argument lists (never shell=True)
so that resource-group names and other externally-influenced values can never be interpreted
as shell syntax.
"""

import json
import subprocess

from config import settings

_TIMEOUT_SECONDS = 30


class AwsCliError(RuntimeError):
    def __init__(self, command: list[str], stderr: str) -> None:
        self.command = command
        self.stderr = stderr
        super().__init__(f"`{' '.join(command)}` failed: {stderr.strip()}")


def _run(args: list[str]) -> object:
    """Run an `aws` CLI subcommand and parse its JSON output. `args` excludes the leading
    `aws` and the `--output json` flag, both of which are added here.
    """
    command = ["aws", *args, "--output", "json"]
    if settings.aws_region:
        command += ["--region", settings.aws_region]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise AwsCliError(command, result.stderr)
    if not result.stdout.strip():
        return {}
    return json.loads(result.stdout)


def list_resource_groups() -> list[dict]:
    data = _run(["resource-groups", "list-groups"])
    groups = data.get("GroupIdentifiers", []) if isinstance(data, dict) else []
    return [{"name": g["GroupName"], "description": g.get("Description")} for g in groups]


def list_group_resources(group_name: str) -> list[str]:
    data = _run(["resource-groups", "list-group-resources", "--group-name", group_name])
    identities = data.get("ResourceIdentifiers", []) if isinstance(data, dict) else []
    return [r["ResourceArn"] for r in identities]


def parse_arn(arn: str) -> tuple[str, str, str] | None:
    """Return (service, resource_type, resource_id) from an ARN, or None if it's malformed."""
    segments = arn.split(":", 5)
    if len(segments) < 6:
        return None
    service = segments[2]
    resource_part = segments[5]
    if "/" in resource_part:
        resource_type, resource_id = resource_part.split("/", 1)
    elif ":" in resource_part:
        resource_type, resource_id = resource_part.split(":", 1)
    else:
        # e.g. S3 bucket ARNs (`arn:aws:s3:::my-bucket`) have no resource-type segment.
        resource_type, resource_id = service, resource_part
    return service, resource_type, resource_id


def _describe_ec2_instances(instance_ids: list[str]) -> dict[str, dict]:
    data = _run(["ec2", "describe-instances", "--instance-ids", *instance_ids])
    details: dict[str, dict] = {}
    for reservation in data.get("Reservations", []):
        for instance in reservation.get("Instances", []):
            details[instance["InstanceId"]] = {
                "instance_type": instance.get("InstanceType"),
                "state": instance.get("State", {}).get("Name"),
                "launch_time": str(instance.get("LaunchTime")),
            }
    return details


def _describe_ebs_volumes(volume_ids: list[str]) -> dict[str, dict]:
    data = _run(["ec2", "describe-volumes", "--volume-ids", *volume_ids])
    details: dict[str, dict] = {}
    for volume in data.get("Volumes", []):
        details[volume["VolumeId"]] = {
            "size_gb": volume.get("Size"),
            "volume_type": volume.get("VolumeType"),
            "state": volume.get("State"),
            "iops": volume.get("Iops"),
            "attached": bool(volume.get("Attachments")),
        }
    return details


def _describe_elastic_ips() -> dict[str, dict]:
    data = _run(["ec2", "describe-addresses"])
    details: dict[str, dict] = {}
    for address in data.get("Addresses", []):
        allocation_id = address.get("AllocationId")
        if not allocation_id:
            continue
        details[allocation_id] = {
            "public_ip": address.get("PublicIp"),
            "attached": bool(address.get("AssociationId")),
        }
    return details


def _describe_rds_instance(db_instance_id: str) -> dict:
    data = _run(["rds", "describe-db-instances", "--db-instance-identifier", db_instance_id])
    instances = data.get("DBInstances", [])
    if not instances:
        return {}
    instance = instances[0]
    return {
        "instance_class": instance.get("DBInstanceClass"),
        "engine": instance.get("Engine"),
        "multi_az": instance.get("MultiAZ"),
        "storage_gb": instance.get("AllocatedStorage"),
    }


def _get_bucket_lifecycle(bucket_name: str) -> dict:
    try:
        _run(["s3api", "get-bucket-lifecycle-configuration", "--bucket", bucket_name])
        return {"has_lifecycle_policy": True}
    except AwsCliError as exc:
        if "NoSuchLifecycleConfiguration" in exc.stderr:
            return {"has_lifecycle_policy": False}
        raise


def _describe_log_groups() -> dict[str, dict]:
    data = _run(["logs", "describe-log-groups"])
    details: dict[str, dict] = {}
    for group in data.get("logGroups", []):
        details[group["logGroupName"]] = {"retention_days": group.get("retentionInDays")}
    return details


def enrich_resources(arns: list[str]) -> list[dict]:
    """Parse each ARN and, for supported resource types, attach enriched config details
    fetched from the relevant `aws` CLI describe command. Unsupported types are passed
    through with only their ARN.
    """
    parsed = [(arn, parse_arn(arn)) for arn in arns]

    ec2_instance_ids = [
        rid for arn, p in parsed if p and p[0] == "ec2" and p[1] == "instance" for rid in [p[2]]
    ]
    ebs_volume_ids = [
        rid for arn, p in parsed if p and p[0] == "ec2" and p[1] == "volume" for rid in [p[2]]
    ]
    needs_eip_lookup = any(p and p[0] == "ec2" and p[1] == "elastic-ip" for _, p in parsed)
    needs_log_group_lookup = any(p and p[0] == "logs" for _, p in parsed)

    ec2_details = _describe_ec2_instances(ec2_instance_ids) if ec2_instance_ids else {}
    ebs_details = _describe_ebs_volumes(ebs_volume_ids) if ebs_volume_ids else {}
    eip_details = _describe_elastic_ips() if needs_eip_lookup else {}
    log_group_details = _describe_log_groups() if needs_log_group_lookup else {}

    resources: list[dict] = []
    for arn, p in parsed:
        if p is None:
            resources.append({"arn": arn, "resource_type": "unknown", "resource_id": arn})
            continue

        service, resource_type, resource_id = p
        resource = {
            "arn": arn,
            "service": service,
            "resource_type": resource_type,
            "resource_id": resource_id,
        }

        if service == "ec2" and resource_type == "instance":
            resource["details"] = ec2_details.get(resource_id, {})
        elif service == "ec2" and resource_type == "volume":
            resource["details"] = ebs_details.get(resource_id, {})
        elif service == "ec2" and resource_type == "elastic-ip":
            resource["details"] = eip_details.get(resource_id, {})
        elif service == "rds" and resource_type == "db":
            resource["details"] = _describe_rds_instance(resource_id)
        elif service == "s3":
            resource["details"] = _get_bucket_lifecycle(resource_id)
        elif service == "logs" and resource_type == "log-group":
            resource["details"] = log_group_details.get(resource_id, {})
        else:
            resource["details"] = {}

        resources.append(resource)

    return resources
