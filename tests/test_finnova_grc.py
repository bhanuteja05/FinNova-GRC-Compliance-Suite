from pathlib import Path

from scripts.grc_validator import (
    ROOT_DIR,
    audit_iam_policy_document,
    run_all_checks,
    validate_deliverables,
    validate_policy_clauses,
    write_evidence_report,
)
from scripts.iac_cloud_auditor import audit_aws_baseline


def test_excel_deliverables_contain_expected_risks_and_controls() -> None:
    summary = validate_deliverables(ROOT_DIR)
    assert summary["risk_count"] == 15
    assert summary["control_count"] == 25


def test_corporate_policies_include_indian_statutory_clauses() -> None:
    missing = validate_policy_clauses(ROOT_DIR)
    assert all(not items for items in missing.values()), f"Missing clauses: {missing}"


def test_iam_auditor_flags_unsafe_and_passes_compliant_policy() -> None:
    unsafe_doc = {
        "Statement": [{"Sid": "FullAdmin", "Effect": "Allow", "Action": "*", "Resource": "*"}]
    }
    unsafe_findings = audit_iam_policy_document("UnsafeRole", unsafe_doc)
    rule_ids = {f.rule_id for f in unsafe_findings}
    assert {"FN-IAM-001", "FN-IAM-002", "FN-IAM-003"} == rule_ids

    compliant_doc = {
        "Statement": [
            {
                "Sid": "ScopedRead",
                "Effect": "Allow",
                "Action": ["s3:GetObject"],
                "Resource": ["arn:aws:s3:::finnova-kyc/*"],
                "Condition": {"Bool": {"aws:MultiFactorAuthPresent": "true"}},
            }
        ]
    }
    assert audit_iam_policy_document("CompliantRole", compliant_doc) == []


def test_end_to_end_grc_validator_suite(tmp_path) -> None:
    summary = run_all_checks(ROOT_DIR)
    assert summary["policies_checked"] == 3
    assert summary["iam_policies_audited"] == 2
    assert len(summary["iam_findings"]) == 3
    assert len(summary["cloud_findings"]) == 4

    ev_path = tmp_path / "evidence.md"
    write_evidence_report(summary, ev_path)
    assert "FN-IAC-S3-PUBLIC" in ev_path.read_text(encoding="utf-8")


def test_aws_iac_auditor_passes_hardened_baseline() -> None:
    hardened = {
        "s3_buckets": [{"name": "ok", "block_public_acls": True, "block_public_policy": True}],
        "rds_instances": [{"id": "ok-db", "storage_encrypted": True}],
        "security_groups": [{"id": "sg-ok", "ingress": [{"port": 443, "cidr": "0.0.0.0/0"}]}],
        "cloudtrail": {"is_multi_region_trail": True, "retention_days": 180},
    }
    assert audit_aws_baseline(hardened) == []
