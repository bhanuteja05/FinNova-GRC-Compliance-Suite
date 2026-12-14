"""Cloud Infrastructure-as-Code (AWS S3/RDS/SG/CloudTrail) GRC Auditor."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CloudFinding:
    rule_id: str
    severity: str
    resource: str
    control_mapping: str
    message: str


def audit_aws_baseline(config: dict[str, Any]) -> list[CloudFinding]:
    """Audit AWS baseline snapshot against ISO 27001, DPDP Sec 8(5), and CERT-In 180-day rules."""
    findings: list[CloudFinding] = []

    for bucket in config.get("s3_buckets", []):
        if not (bucket.get("block_public_acls") and bucket.get("block_public_policy")):
            findings.append(
                CloudFinding(
                    rule_id="FN-IAC-S3-PUBLIC",
                    severity="CRITICAL",
                    resource=f"s3://{bucket.get('name')}",
                    control_mapping="RSK-001 | ISO A.8.9 | DPDP Sec 8(5)",
                    message="S3 bucket lacks BlockPublicAcls / BlockPublicPolicy protection.",
                )
            )

    for db in config.get("rds_instances", []):
        if not db.get("storage_encrypted"):
            findings.append(
                CloudFinding(
                    rule_id="FN-IAC-RDS-ENCRYPT",
                    severity="HIGH",
                    resource=f"rds:{db.get('id')}",
                    control_mapping="ISO A.8.24 | DPDP Sec 8(5)",
                    message="RDS database storage encryption at rest is disabled.",
                )
            )

    sensitive_ports = {22, 3389, 5432, 3306}
    for sg in config.get("security_groups", []):
        for rule in sg.get("ingress", []):
            if rule.get("cidr") in {"0.0.0.0/0", "::/0"} and rule.get("port") in sensitive_ports:
                findings.append(
                    CloudFinding(
                        rule_id="FN-IAC-SG-OPEN",
                        severity="CRITICAL",
                        resource=f"sg:{sg.get('id')}:{rule.get('port')}",
                        control_mapping="ISO A.8.20 | CIS AWS 5.2",
                        message=f"Management/DB port {rule.get('port')} exposed to {rule.get('cidr')}.",
                    )
                )

    ct = config.get("cloudtrail", {})
    if not ct.get("is_multi_region_trail") or int(ct.get("retention_days", 0)) < 180:
        findings.append(
            CloudFinding(
                rule_id="FN-IAC-CLOUDTRAIL-RETENTION",
                severity="HIGH",
                resource="cloudtrail:global",
                control_mapping="RSK-005 | ISO A.8.15 | CERT-In 2022 (180-day logs)",
                message="CloudTrail must be multi-region with >= 180 days rolling retention in India.",
            )
        )

    return findings
