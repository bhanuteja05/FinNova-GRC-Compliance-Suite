"""Automated GRC-as-Code Validator & AWS IAM Least-Privilege Policy Auditor.

Verifies:
1. Integrity of Excel deliverables (FinNova_Risk_Register.xlsx & ISO27001_SoA_Gap_Analysis.xlsx)
2. Mandatory regulatory clauses across corporate Markdown policies (ISO 27001, DPDP Act, CERT-In 6h)
3. Least-privilege & MFA enforcement across sample AWS IAM policy documents
"""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scripts.iac_cloud_auditor import CloudFinding, audit_aws_baseline

ROOT_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class IAMFinding:
    policy_name: str
    statement_id: str
    severity: str
    rule_id: str
    message: str


def extract_xlsx_text_tokens(xlsx_path: Path) -> tuple[list[str], list[str]]:
    """Return (sheet_names, cell_strings) from an .xlsx archive using stdlib only."""
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        wb_xml = ET.fromstring(zf.read("xl/workbook.xml"))
        ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        sheets = [
            el.attrib.get("name", "")
            for el in wb_xml.findall(".//main:sheets/main:sheet", ns)
        ]
        strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_xml = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_xml.findall(".//main:si", ns):
                text_parts = [t.text or "" for t in si.findall(".//main:t", ns)]
                strings.append("".join(text_parts))
        for name in zf.namelist():
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml"):
                ws_xml = ET.fromstring(zf.read(name))
                for t in ws_xml.findall(".//main:is/main:t", ns):
                    if t.text:
                        strings.append(t.text)
                for v in ws_xml.findall(".//main:c[@t='str']/main:v", ns):
                    if v.text:
                        strings.append(v.text)
        return sheets, strings


def validate_deliverables(root: Path = ROOT_DIR) -> dict[str, Any]:
    risk_xlsx = root / "deliverables" / "FinNova_Risk_Register.xlsx"
    soa_xlsx = root / "deliverables" / "ISO27001_SoA_Gap_Analysis.xlsx"

    if not risk_xlsx.exists() or not soa_xlsx.exists():
        raise FileNotFoundError("Missing required .xlsx deliverables in deliverables/")

    risk_sheets, risk_strings = extract_xlsx_text_tokens(risk_xlsx)
    soa_sheets, soa_strings = extract_xlsx_text_tokens(soa_xlsx)

    risk_ids = sorted({s for s in risk_strings if re.fullmatch(r"RSK-\d{3}", s)})
    iso_controls = sorted({s for s in soa_strings if re.fullmatch(r"A\.\d+\.\d+", s)})

    assert "Risk Register" in risk_sheets, f"Expected 'Risk Register' sheet, got {risk_sheets}"
    assert len(risk_ids) == 15, f"Expected 15 RSK IDs, found {len(risk_ids)}"
    assert "SoA & Gap Analysis" in soa_sheets, f"Expected 'SoA & Gap Analysis', got {soa_sheets}"
    assert len(iso_controls) == 25, f"Expected 25 ISO Annex A controls, found {len(iso_controls)}"

    return {
        "risk_sheets": risk_sheets,
        "risk_count": len(risk_ids),
        "soa_sheets": soa_sheets,
        "control_count": len(iso_controls),
    }


def validate_policy_clauses(root: Path = ROOT_DIR) -> dict[str, list[str]]:
    """Verify corporate Markdown policies include mandatory Indian statutory & ISMS clauses."""
    required_clauses = {
        "policies/01_Information_Security_Policy.md": ["ISO/IEC 27001", "DPDP", "CERT-In"],
        "policies/02_Access_Control_Policy.md": ["MFA", "RBAC", "IAM"],
        "policies/03_Incident_Response_Policy.md": ["6 hour", "180", "Sec 8(6)"],
    }
    report: dict[str, list[str]] = {}
    for rel_path, keywords in required_clauses.items():
        content = (root / rel_path).read_text(encoding="utf-8")
        lowered = content.lower()
        missing = [
            kw for kw in keywords
            if kw.lower() not in lowered and kw.lower().replace(" ", "-") not in lowered
        ]
        report[rel_path] = missing
    return report


def audit_iam_policy_document(policy_name: str, doc: dict[str, Any]) -> list[IAMFinding]:
    """Audit an AWS IAM JSON policy document against CIS AWS / FinNova FN-POL-002 rules."""
    findings: list[IAMFinding] = []
    for idx, stmt in enumerate(doc.get("Statement", [])):
        if stmt.get("Effect") != "Allow":
            continue
        sid = str(stmt.get("Sid") or f"Statement-{idx}")
        actions = stmt.get("Action", [])
        if isinstance(actions, str):
            actions = [actions]
        resources = stmt.get("Resource", [])
        if isinstance(resources, str):
            resources = [resources]

        if "*" in actions or any(a.endswith(":*") for a in actions):
            findings.append(
                IAMFinding(
                    policy_name=policy_name,
                    statement_id=sid,
                    severity="CRITICAL",
                    rule_id="FN-IAM-001",
                    message="Wildcard administrative Action ('*' or 'service:*') violates least privilege (ISO A.8.2).",
                )
            )
        if "*" in resources:
            findings.append(
                IAMFinding(
                    policy_name=policy_name,
                    statement_id=sid,
                    severity="HIGH",
                    rule_id="FN-IAM-002",
                    message="Wildcard Resource '*' permits unrestricted blast radius across AWS accounts/buckets.",
                )
            )
        cond_str = json.dumps(stmt.get("Condition", {})).lower()
        if "multifactorauthpresent" not in cond_str:
            findings.append(
                IAMFinding(
                    policy_name=policy_name,
                    statement_id=sid,
                    severity="HIGH",
                    rule_id="FN-IAM-003",
                    message="Sensitive Allow statement lacks explicit aws:MultiFactorAuthPresent condition (ISO A.8.5).",
                )
            )
    return findings


def run_all_checks(root: Path = ROOT_DIR) -> dict[str, Any]:
    deliverable_summary = validate_deliverables(root)
    policy_missing = validate_policy_clauses(root)
    unmet_policies = {k: v for k, v in policy_missing.items() if v}
    if unmet_policies:
        raise AssertionError(f"Missing statutory clauses in policies: {unmet_policies}")

    iam_sample = json.loads(
        (root / "policies" / "iam_samples" / "finnova_prod_iam_audit.json").read_text(encoding="utf-8")
    )
    iam_findings: list[IAMFinding] = []
    for entry in iam_sample.get("policies", []):
        iam_findings.extend(audit_iam_policy_document(entry["name"], entry["document"]))

    iac_baseline = json.loads(
        (root / "policies" / "iac_samples" / "finnova_aws_baseline.json").read_text(encoding="utf-8")
    )
    cloud_findings: list[CloudFinding] = audit_aws_baseline(iac_baseline)

    return {
        "deliverables": deliverable_summary,
        "policies_checked": len(policy_missing),
        "iam_policies_audited": len(iam_sample.get("policies", [])),
        "iam_findings": iam_findings,
        "cloud_findings": cloud_findings,
    }


def write_evidence_report(summary: dict[str, Any], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# FinNova Automated GRC & Cloud Compliance Evidence Report",
        "",
        f"- **Risk Register Validated:** {summary['deliverables']['risk_count']} risks (`RSK-001`–`RSK-015`)",
        f"- **ISO 27001:2022 SoA Validated:** {summary['deliverables']['control_count']} Annex A controls",
        f"- **Corporate Policies Audited:** {summary['policies_checked']} compliant with DPDP & CERT-In 6h clauses",
        f"- **IAM Policy Findings:** {len(summary['iam_findings'])}",
        f"- **AWS Baseline IaC Findings:** {len(summary['cloud_findings'])}",
        "",
        "## AWS IAM & Infrastructure Audit Findings",
        "",
        "| Severity | Rule ID | Resource / Policy | Control Mapping / Detail |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for f in summary["iam_findings"]:
        lines.append(f"| **{f.severity}** | `{f.rule_id}` | `{f.policy_name}/{f.statement_id}` | {f.message} |")
    for cf in summary["cloud_findings"]:
        lines.append(f"| **{cf.severity}** | `{cf.rule_id}` | `{cf.resource}` | {cf.control_mapping} — {cf.message} |")
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    summary = run_all_checks()
    write_evidence_report(summary, ROOT_DIR / "reports" / "Compliance_Audit_Evidence.md")
    print("[PASS] Deliverables validated:", summary["deliverables"])
    print(f"[PASS] Policies verified: {summary['policies_checked']} corporate policies compliant")
    print(
        f"[INFO] IAM Findings: {len(summary['iam_findings'])} | "
        f"AWS Baseline Findings: {len(summary['cloud_findings'])}"
    )
    for f in summary["iam_findings"]:
        print(f"  - [{f.severity}] {f.rule_id} ({f.policy_name}/{f.statement_id}): {f.message}")
    for cf in summary["cloud_findings"]:
        print(f"  - [{cf.severity}] {cf.rule_id} ({cf.resource}): {cf.message}")
    sys.exit(0)
