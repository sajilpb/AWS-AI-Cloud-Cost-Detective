import json

import anthropic

from config import settings

_MODEL = "claude-opus-4-8"

_REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {
            "type": "object",
            "properties": {
                "resource_count": {"type": "integer"},
                "estimated_monthly_savings_usd": {"type": "number"},
            },
            "required": ["resource_count", "estimated_monthly_savings_usd"],
            "additionalProperties": False,
        },
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "resource_id": {"type": "string"},
                    "resource_type": {"type": "string"},
                    "resource_name": {"type": "string"},
                    "issue_type": {
                        "type": "string",
                        "enum": ["over_provisioned", "unused", "misconfigured", "storage_logging"],
                    },
                    "severity": {"type": "string", "enum": ["low", "medium", "high"]},
                    "description": {"type": "string"},
                    "estimated_monthly_savings_usd": {"type": ["number", "null"]},
                    "suggested_fix": {"type": "string"},
                    "fix_command": {"type": ["string", "null"]},
                },
                "required": [
                    "resource_id",
                    "resource_type",
                    "resource_name",
                    "issue_type",
                    "severity",
                    "description",
                    "estimated_monthly_savings_usd",
                    "suggested_fix",
                    "fix_command",
                ],
                "additionalProperties": False,
            },
        },
    },
    "required": ["summary", "findings"],
    "additionalProperties": False,
}

_SYSTEM_PROMPT = """\
You are a cloud cost optimization analyst. You are given a list of AWS resources from one \
AWS Resource Group, each with an ARN and (where available) enriched configuration details \
fetched via the AWS CLI. Identify cost issues among them:

- over_provisioned: EC2 instances, RDS databases, or other compute/storage sized larger than \
a reasonable default workload needs.
- unused: EBS volumes not attached to any instance, Elastic IPs with no association, or \
otherwise idle resources.
- misconfigured: wrong pricing tier, no Multi-AZ where it would matter, missing auto-shutdown, \
no reserved instances/savings plan for steady-state usage.
- storage_logging: S3 buckets with no lifecycle policy, CloudWatch log groups with no \
retention period set (never expire).

Only report a finding when the resource's details actually support it — do not invent an \
issue for a resource type you have no configuration details for. Give a rough but reasonable \
`estimated_monthly_savings_usd` for cost-related findings (or null if not applicable), and a \
concrete `fix_command` (an AWS CLI command) where the fix can be expressed as one.\
"""


def analyze_resources(resource_group: str, resources: list[dict]) -> dict:
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    user_content = (
        f"Resource Group: {resource_group}\n\n"
        f"Resources ({len(resources)} total):\n"
        f"{json.dumps(resources, indent=2, default=str)}"
    )

    response = client.messages.create(
        model=_MODEL,
        max_tokens=8000,
        system=_SYSTEM_PROMPT,
        output_config={
            "effort": "medium",
            "format": {"type": "json_schema", "schema": _REPORT_SCHEMA},
        },
        messages=[{"role": "user", "content": user_content}],
    )

    text_block = next(block for block in response.content if block.type == "text")
    return json.loads(text_block.text)
