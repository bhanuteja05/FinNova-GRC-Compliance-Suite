"""Generate FinNova Cloud Pvt. Ltd. GRC Excel deliverables.

Produces two formatted, formula-driven workbooks in ``deliverables/``:
1. ``FinNova_Risk_Register.xlsx`` (Enterprise Risk Register + 5x5 Matrix & Summary)
2. ``ISO27001_SoA_Gap_Analysis.xlsx`` (25-control ISO 27001:2022 SoA + Readiness Summary)

Run from anywhere:
    python scripts/generate_grc_workbooks.py
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

# ---------------------------------------------------------------------------
# Color Palette & Reusable Styles (Big 4 Executive Theme)
# ---------------------------------------------------------------------------
NAVY = "1B365D"
SLATE_HEADER = "2C4D75"
SUBHEADER_BG = "E8EEF5"
ZEBRA_BG = "F8FAFC"
BORDER_GRAY = "CBD5E1"
BORDER_DARK = "94A3B8"

RED_FILL = "C00000"
ORANGE_FILL = "ED7D31"
YELLOW_FILL = "FFC000"
GREEN_FILL = "70AD47"

SOFT_RED_BG = "FEE2E2"
SOFT_RED_FG = "991B1B"
SOFT_AMBER_BG = "FEF3C7"
SOFT_AMBER_FG = "92400E"
SOFT_GREEN_BG = "DCFCE7"
SOFT_GREEN_FG = "166534"
SOFT_GRAY_BG = "E2E8F0"
SOFT_GRAY_FG = "475569"

THIN_BORDER = Border(
    left=Side(style="thin", color=BORDER_GRAY),
    right=Side(style="thin", color=BORDER_GRAY),
    top=Side(style="thin", color=BORDER_GRAY),
    bottom=Side(style="thin", color=BORDER_GRAY),
)
MEDIUM_BOX_BORDER = Border(
    left=Side(style="thin", color=BORDER_DARK),
    right=Side(style="thin", color=BORDER_DARK),
    top=Side(style="thin", color=BORDER_DARK),
    bottom=Side(style="thin", color=BORDER_DARK),
)

HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor=NAVY)
SECTION_FONT = Font(name="Calibri", size=12, bold=True, color=NAVY)
TITLE_FONT = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
SUBTITLE_FONT = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
SUBHEADER_FONT = Font(name="Calibri", size=10, bold=True, color=NAVY)
SUBHEADER_FILL = PatternFill("solid", fgColor=SUBHEADER_BG)
BODY_FONT = Font(name="Calibri", size=10, color="1E293B")
BOLD_BODY_FONT = Font(name="Calibri", size=10, bold=True, color="1E293B")

RATING_STYLES = {
    "Critical": (PatternFill("solid", fgColor=RED_FILL), Font(name="Calibri", size=10, bold=True, color="FFFFFF")),
    "High": (PatternFill("solid", fgColor=ORANGE_FILL), Font(name="Calibri", size=10, bold=True, color="FFFFFF")),
    "Medium": (PatternFill("solid", fgColor=YELLOW_FILL), Font(name="Calibri", size=10, bold=True, color="1F2937")),
    "Low": (PatternFill("solid", fgColor=GREEN_FILL), Font(name="Calibri", size=10, bold=True, color="FFFFFF")),
}

STATUS_STYLES = {
    "Open": (PatternFill("solid", fgColor=SOFT_RED_BG), Font(name="Calibri", size=10, bold=True, color=SOFT_RED_FG)),
    "In Progress": (PatternFill("solid", fgColor=SOFT_AMBER_BG), Font(name="Calibri", size=10, bold=True, color=SOFT_AMBER_FG)),
    "Mitigated": (PatternFill("solid", fgColor=SOFT_GREEN_BG), Font(name="Calibri", size=10, bold=True, color=SOFT_GREEN_FG)),
    "Implemented": (PatternFill("solid", fgColor=GREEN_FILL), Font(name="Calibri", size=10, bold=True, color="FFFFFF")),
    "Partially Implemented": (PatternFill("solid", fgColor=YELLOW_FILL), Font(name="Calibri", size=10, bold=True, color="1F2937")),
    "Not Implemented": (PatternFill("solid", fgColor=RED_FILL), Font(name="Calibri", size=10, bold=True, color="FFFFFF")),
    "Not Applicable": (PatternFill("solid", fgColor=SOFT_GRAY_BG), Font(name="Calibri", size=10, bold=True, color=SOFT_GRAY_FG)),
}


def score_to_rating(score: int) -> str:
    """Map a 1-25 risk score to a 4-tier qualitative rating."""
    if score >= 16:
        return "Critical"
    if score >= 10:
        return "High"
    if score >= 5:
        return "Medium"
    return "Low"


def style_range_header(ws: Worksheet, row_idx: int, headers: list[str]) -> None:
    """Write and style a primary table header row."""
    ws.row_dimensions[row_idx].height = 32
    for col_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=text)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.border = THIN_BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def apply_score_conditional_formatting(ws: Worksheet, cell_range: str) -> None:
    """Attach Red/Orange/Yellow/Green CellIsRules to numeric score cells."""
    rules = [
        CellIsRule(operator="greaterThanOrEqual", formula=["16"], stopIfTrue=True, fill=RATING_STYLES["Critical"][0], font=RATING_STYLES["Critical"][1]),
        CellIsRule(operator="between", formula=["10", "15"], stopIfTrue=True, fill=RATING_STYLES["High"][0], font=RATING_STYLES["High"][1]),
        CellIsRule(operator="between", formula=["5", "9"], stopIfTrue=True, fill=RATING_STYLES["Medium"][0], font=RATING_STYLES["Medium"][1]),
        CellIsRule(operator="lessThanOrEqual", formula=["4"], stopIfTrue=True, fill=RATING_STYLES["Low"][0], font=RATING_STYLES["Low"][1]),
    ]
    for rule in rules:
        ws.conditional_formatting.add(cell_range, rule)


def apply_text_conditional_formatting(ws: Worksheet, cell_range: str, mapping: dict[str, tuple[PatternFill, Font]]) -> None:
    """Attach conditional formatting rules matching exact status/rating strings."""
    for label, (fill, font) in mapping.items():
        ws.conditional_formatting.add(
            cell_range,
            CellIsRule(operator="equal", formula=[f'"{label}"'], stopIfTrue=True, fill=fill, font=font),
        )


def auto_fit_columns(
    ws: Worksheet,
    fixed_widths: dict[int, float] | None = None,
    min_width: float = 11.0,
    max_width: float = 44.0,
) -> dict[int, float]:
    """Set readable column widths and return final column width map."""
    fixed_widths = fixed_widths or {}
    widths: dict[int, float] = {}
    for col_idx in range(1, ws.max_column + 1):
        if col_idx in fixed_widths:
            width = fixed_widths[col_idx]
        else:
            max_len = 0
            for row_idx in range(1, ws.max_row + 1):
                val = ws.cell(row=row_idx, column=col_idx).value
                if val is None:
                    continue
                text = str(val)
                if text.startswith("="):
                    # Formulas evaluate to shorter labels/numbers; size using header or fallback.
                    continue
                longest_line = max((len(line) for line in text.splitlines()), default=0)
                max_len = max(max_len, longest_line)
            width = min(max(max_len + 4, min_width), max_width)
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = width
        widths[col_idx] = width
    return widths


def adjust_wrapped_row_heights(
    ws: Worksheet,
    start_row: int,
    end_row: int,
    col_widths: dict[int, float],
    line_height: float = 14.5,
    min_height: float = 24.0,
) -> None:
    """Estimate wrapped line counts per cell so long descriptions are never clipped."""
    for row_idx in range(start_row, end_row + 1):
        max_lines = 1
        for col_idx, width in col_widths.items():
            val = ws.cell(row=row_idx, column=col_idx).value
            if val is None:
                continue
            text = str(val)
            if text.startswith("="):
                continue
            usable_chars = max(int(width - 2), 8)
            lines = 0
            for paragraph in text.splitlines() or [""]:
                lines += max(1, math.ceil(len(paragraph) / usable_chars))
            max_lines = max(max_lines, lines)
        ws.row_dimensions[row_idx].height = max(min_height, max_lines * line_height + 8)


# ---------------------------------------------------------------------------
# Dataset 1: Enterprise Risk Register (15 FinNova Cloud Pvt. Ltd. Risks)
# ---------------------------------------------------------------------------
RISK_DATA = [
    (
        "RSK-001",
        "AWS S3 Buckets (finnova-kyc-prod, finnova-txn-exports)",
        "External data exfiltration or public exposure of customer PAN, KYC PDFs, and settlement exports",
        "Absence of org-wide S3 Block Public Access SCPs, permissive bucket ACL overrides, and unmonitored policy drift",
        4, 5,
        "A.8.9, A.8.12, A.5.23",
        "PR.DS-01, PR.PS-01, DE.CM-09",
        "Enforce AWS Organizations SCP blocking public S3 access; mandate KMS CMK encryption; deploy AWS Config auto-remediation and Amazon Macie PII scanning.",
        "VP of Cloud Infrastructure",
        1, 4,
        "In Progress",
    ),
    (
        "RSK-002",
        "AWS IAM Root, Console & CI/CD Programmatic Accounts",
        "Account takeover via credential stuffing, phishing, or leaked static IAM keys",
        "14 legacy IAM users lack enforced MFA; long-lived static access keys embedded in CI/CD runners and developer workstations",
        5, 5,
        "A.8.5, A.8.2, A.5.15",
        "PR.AA-01, PR.AA-03, PR.AA-05",
        "Lock root MFA hardware token in physical vault; federate all engineers via Okta IAM Identity Center with phishing-resistant MFA; replace static keys with OIDC/STS.",
        "Head of InfoSec (CISO)",
        1, 4,
        "In Progress",
    ),
    (
        "RSK-003",
        "Customer Onboarding Portal & RDS PII Ledger",
        "Regulatory enforcement and statutory penalty (up to INR 250 Cr) under India DPDP Act 2023",
        "Bundled privacy consent lacking itemized purpose notice, missing automated consent withdrawal ledger, and undefined 90-day erasure triggers",
        4, 5,
        "A.5.34, A.5.31, A.8.10",
        "GV.OC-03, GV.PO-01, PR.DS-10",
        "Deploy DPDP Sec 5-6 itemized consent manager & withdrawal ledger; build Data Principal Rights portal (access, erasure, grievance SLA); complete DPIA & appoint DPO.",
        "Data Protection Officer (DPO)",
        2, 4,
        "Open",
    ),
    (
        "RSK-004",
        "FinNova Core Payment API Gateway & EKS Microservices",
        "Remote code execution, BOLA/IDOR, or transaction tampering via exploited CVEs",
        "No formal vulnerability remediation SLA; container images and third-party dependencies deployed without CI/CD SAST/SCA/DAST security gates",
        4, 4,
        "A.8.8, A.8.25, A.8.28",
        "ID.RA-01, PR.PS-02, DE.CM-09",
        "Enforce SAST, SCA (Trivy/Snyk) & DAST gates in GitHub Actions; adopt SLAs (Critical 48h, High 7d, Med 30d); enable AWS WAF managed rules & quarterly OWASP API pentests.",
        "VP of Engineering",
        2, 3,
        "In Progress",
    ),
    (
        "RSK-005",
        "SOC / Incident Response Playbooks, CloudTrail & SIEM",
        "Delayed breach containment and breach of CERT-In 6-hour & DPDP Sec 8(6) reporting mandates",
        "IR playbooks never tested via tabletop drills; logs dispersed across services with <90-day retention and missing NTP time synchronization",
        3, 5,
        "A.5.24, A.5.26, A.8.15",
        "RS.MA-01, RS.CO-02, DE.AE-02",
        "Centralize immutable CloudTrail/API/DB logs in ap-south-1 S3 Object Lock for 180+ days with NTP sync; pre-stage CERT-In 6h & DPBI templates; run semi-annual IR drills.",
        "Head of InfoSec (CISO)",
        2, 3,
        "Open",
    ),
    (
        "RSK-006",
        "Third-Party eKYC, Credit Bureau & Analytics Vendors",
        "Supply-chain compromise or sub-processor breach exposing merchant PII and KYC artifacts",
        "Critical SaaS/API vendors onboarded without SOC 2/ISO 27001 review, risk scoring, or binding DPDP Data Processing Agreements (DPAs)",
        3, 5,
        "A.5.19, A.5.21, A.5.22",
        "GV.SC-01, GV.SC-06, ID.RA-06",
        "Mandate TPRM security due diligence prior to vendor contracting; execute DPAs with 6-hour incident notification SLAs; enforce tokenized least-privilege API scopes.",
        "Procurement & Legal / DPO",
        2, 5,
        "Open",
    ),
    (
        "RSK-007",
        "Production RDS PostgreSQL Financial Ledger & EKS Cluster",
        "Insider misuse or lateral movement altering settlement balances or dumping PII tables",
        "12 engineers hold standing db_admin / cluster-admin roles; manual offboarding and absence of quarterly user access reviews",
        4, 3,
        "A.5.18, A.8.2, A.6.5",
        "PR.AA-05, PR.AA-01, GV.RR-02",
        "Replace standing admin roles with Just-in-Time (JIT) ephemeral access tied to approved tickets; automate HRIS-to-Okta <1h offboarding; institute quarterly access reviews.",
        "Head of Platform Engineering",
        2, 3,
        "In Progress",
    ),
    (
        "RSK-008",
        "Staging/QA Databases, Corporate Slack & Endpoints",
        "Unintended disclosure of live customer PII via non-prod environments or collaboration tools",
        "Production RDS snapshots restored into staging without PII masking; lack of SaaS and endpoint Data Loss Prevention (DLP) policies",
        3, 4,
        "A.8.12, A.8.33, A.5.12",
        "PR.DS-01, PR.DS-10, DE.CM-06",
        "Implement automated PII tokenization pipeline for staging DB refreshes; enable Google Workspace & endpoint DLP rules blocking unapproved PAN/account exfiltration.",
        "VP of Engineering",
        2, 3,
        "Open",
    ),
    (
        "RSK-009",
        "RDS Snapshots, S3 Ledger Archives & EKS Stateful Workloads",
        "Prolonged payment platform outage (>24h) or irreversible data loss from ransomware/outage",
        "Daily RDS backups stored only in ap-south-1 without WORM immutability, cross-region ap-south-2 replication, or tested restore procedures",
        3, 4,
        "A.5.30, A.8.13, A.8.14",
        "RC.RP-01, PR.DS-11, ID.IM-04",
        "Configure AWS Backup Vault Lock (WORM) with cross-region copy to ap-south-2 (Hyderabad); define RTO <=4h / RPO <=15m; run quarterly automated failover drills.",
        "VP of Cloud Infrastructure",
        2, 3,
        "In Progress",
    ),
    (
        "RSK-010",
        "GitHub Enterprise Repositories & CI/CD Pipelines",
        "Unauthorized access to banking API credentials, webhook secrets, or DB passwords",
        "Legacy repositories contained hardcoded .env secrets; GitHub Secret Scanning push protection previously disabled across org repos",
        2, 5,
        "A.8.24, A.8.28, A.8.9",
        "PR.DS-02, PR.AA-01, DE.CM-09",
        "Enabled GitHub Secret Scanning & Push Protection org-wide; migrated credentials to AWS Secrets Manager with 90-day automated rotation; purged & rotated exposed keys.",
        "VP of Engineering",
        1, 4,
        "Mitigated",
    ),
    (
        "RSK-011",
        "External AWS ALBs, API Gateway & Internal Pod Traffic",
        "Man-in-the-middle interception of payment telemetry or outage from expired TLS certs",
        "TLS 1.1 previously permitted on two legacy webhook endpoints; manual TLS renewal tracking risked unexpected expiration",
        3, 3,
        "A.8.24, A.8.20",
        "PR.DS-02, PR.IR-01",
        "Enforced TLS 1.2+/1.3 security policy across all AWS ALBs and API Gateway; automated certificate lifecycle via AWS Certificate Manager (ACM); enabled EKS mTLS.",
        "VP of Cloud Infrastructure",
        1, 3,
        "Mitigated",
    ),
    (
        "RSK-012",
        "Corporate & Contractor Endpoints (macOS / Windows)",
        "Ransomware infection or physical loss of unencrypted laptop caching merchant data",
        "18% of contractor laptops lack MDM enrollment, FileVault/BitLocker verification, and active EDR telemetry",
        2, 4,
        "A.8.1, A.8.7, A.7.9",
        "PR.PS-01, PR.AA-03, DE.CM-09",
        "Enforce MDM (Kandji/Intune) + CrowdStrike EDR device posture checks via Okta Device Trust prior to VPN, GitHub, or AWS access; require FDE and 5-min auto-lock.",
        "IT Operations Lead",
        1, 4,
        "In Progress",
    ),
    (
        "RSK-013",
        "Corporate Email (Google Workspace) & Finance Staff",
        "Business Email Compromise (BEC) or credential harvesting causing fraudulent vendor payouts",
        "Security awareness training limited to Day-1 onboarding; no phishing simulation metrics or DPDP privacy modules",
        3, 2,
        "A.6.3, A.6.8",
        "PR.AT-01, PR.AT-02",
        "Launch mandatory quarterly role-based InfoSec & DPDP training; run monthly phishing simulations; enforce out-of-band dual approval for vendor bank modifications.",
        "Head of People & Compliance",
        2, 2,
        "In Progress",
    ),
    (
        "RSK-014",
        "AWS Sandbox Accounts, SaaS Apps & API Subdomains",
        "Unmonitored shadow SaaS tools or orphaned dev instances acting as unpatched entry vectors",
        "Asset inventory maintained manually in spreadsheets without automated AWS discovery or corporate card SaaS spend reconciliation",
        3, 2,
        "A.5.9, A.5.23",
        "ID.AM-01, ID.AM-02, ID.AM-04",
        "Deploy AWS Config Aggregator & Okta/expense shadow-SaaS discovery; enforce mandatory asset ownership and data classification tags across cloud workloads.",
        "IT Operations Lead",
        1, 2,
        "Open",
    ),
    (
        "RSK-015",
        "Bengaluru Corporate Office Workspace & Print Stations",
        "Physical tailgating, shoulder-surfing, or theft of unlocked laptops / printed contracts",
        "Shared floor lobby previously lacked strict visitor escort logs and automated screen-lock / secure print release",
        2, 2,
        "A.7.1, A.7.2, A.7.7",
        "PR.AA-06, PR.IR-02",
        "Implemented RFID zone access control, digital visitor NDA sign-in with mandatory escort, clear-desk checks, and badge-release secure printing.",
        "Workplace & Admin Manager",
        1, 2,
        "Mitigated",
    ),
]


def build_risk_register_workbook(output_path: Path) -> None:
    """Create deliverables/FinNova_Risk_Register.xlsx with live formulas and heatmaps."""
    wb = Workbook()

    # -----------------------------------------------------------------------
    # Sheet 1: Risk Register (Headers in Row 1 so Row 2 uses =E2*F2 verbatim)
    # -----------------------------------------------------------------------
    ws = wb.active
    ws.title = "Risk Register"
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "Risk ID",
        "Asset",
        "Threat",
        "Vulnerability",
        "Inherent Likelihood (1-5)",
        "Inherent Impact (1-5)",
        "Inherent Risk Score",
        "Risk Rating",
        "ISO 27001:2022 Control Ref",
        "NIST CSF 2.0 Mapping",
        "Mitigation Plan",
        "Risk Owner",
        "Residual Likelihood",
        "Residual Impact",
        "Residual Risk Score",
        "Status",
    ]
    style_range_header(ws, 1, headers)

    for idx, row_tuple in enumerate(RISK_DATA, start=2):
        (
            risk_id, asset, threat, vuln,
            inh_l, inh_i, iso_ref, nist_ref,
            mitigation, owner, res_l, res_i, status,
        ) = row_tuple

        inh_score = inh_l * inh_i
        res_score = res_l * res_i
        inh_rating = score_to_rating(inh_score)
        res_rating = score_to_rating(res_score)

        values = [
            risk_id,
            asset,
            threat,
            vuln,
            inh_l,
            inh_i,
            f"=E{idx}*F{idx}",
            f'=IF(G{idx}>=16,"Critical",IF(G{idx}>=10,"High",IF(G{idx}>=5,"Medium","Low")))',
            iso_ref,
            nist_ref,
            mitigation,
            owner,
            res_l,
            res_i,
            f"=M{idx}*N{idx}",
            status,
        ]

        row_bg = PatternFill("solid", fgColor=ZEBRA_BG if idx % 2 == 1 else "FFFFFF")
        for col_idx, val in enumerate(values, start=1):
            cell = ws.cell(row=idx, column=col_idx, value=val)
            cell.border = THIN_BORDER
            cell.font = BOLD_BODY_FONT if col_idx == 1 else BODY_FONT
            cell.fill = row_bg

            if col_idx in (1, 5, 6, 7, 8, 13, 14, 15, 16):
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        # Color-code inherent score, rating, residual score, and status cells
        for target_col, rating_key in ((7, inh_rating), (8, inh_rating), (15, res_rating)):
            c = ws.cell(row=idx, column=target_col)
            c.fill, c.font = RATING_STYLES[rating_key]

        status_cell = ws.cell(row=idx, column=16)
        status_cell.fill, status_cell.font = STATUS_STYLES[status]

    last_row = 1 + len(RISK_DATA)  # Row 16
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:P{last_row}"

    # Conditional formatting so live edits in Excel dynamically update colors
    apply_score_conditional_formatting(ws, f"G2:G{last_row}")
    apply_score_conditional_formatting(ws, f"O2:O{last_row}")
    apply_text_conditional_formatting(ws, f"H2:H{last_row}", RATING_STYLES)
    apply_text_conditional_formatting(ws, f"P2:P{last_row}", STATUS_STYLES)

    fixed_widths = {
        1: 11,   # Risk ID
        2: 30,   # Asset
        3: 32,   # Threat
        4: 38,   # Vulnerability
        5: 14,   # Inh L
        6: 13,   # Inh I
        7: 14,   # Inh Score
        8: 13,   # Risk Rating
        9: 21,   # ISO Ref
        10: 22,  # NIST Ref
        11: 44,  # Mitigation Plan
        12: 24,  # Owner
        13: 13,  # Res L
        14: 13,  # Res I
        15: 14,  # Res Score
        16: 14,  # Status
    }
    col_widths = auto_fit_columns(ws, fixed_widths=fixed_widths)
    adjust_wrapped_row_heights(ws, 2, last_row, col_widths)

    # -----------------------------------------------------------------------
    # Sheet 2: Risk Matrix & Summary
    # -----------------------------------------------------------------------
    ws2 = wb.create_sheet(title="Risk Matrix & Summary")
    ws2.views.sheetView[0].showGridLines = True

    # Title Banner
    ws2.merge_cells("A1:N1")
    banner = ws2["A1"]
    banner.value = "FinNova Cloud Pvt. Ltd. — Enterprise Risk Matrix & Executive Summary"
    banner.font = TITLE_FONT
    banner.fill = HEADER_FILL
    banner.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[1].height = 34

    ws2.merge_cells("A2:N2")
    sub = ws2["A2"]
    sub.value = "Scope: ISO/IEC 27001:2022, NIST CSF 2.0, India DPDP Act 2023 & CERT-In Directions | All summary counts dynamically linked via Excel COUNTIF / COUNTIFS"
    sub.font = SUBTITLE_FONT
    sub.fill = PatternFill("solid", fgColor=SLATE_HEADER)
    sub.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[2].height = 22

    # --- Left Matrix: 5x5 Score Scale (B4:G10) ---
    ws2.merge_cells("B4:G4")
    ws2["B4"].value = "5x5 Risk Scoring Matrix (Likelihood x Impact)"
    ws2["B4"].font = SECTION_FONT
    ws2.row_dimensions[4].height = 24

    impact_labels = [
        (1, "1\nInsignificant"),
        (2, "2\nMinor"),
        (3, "3\nModerate"),
        (4, "4\nMajor"),
        (5, "5\nCatastrophic"),
    ]
    likelihood_labels = [
        (5, "5 - Almost Certain"),
        (4, "4 - Likely"),
        (3, "3 - Possible"),
        (2, "2 - Unlikely"),
        (1, "1 - Rare"),
    ]

    # Header helper row (row 5 holds numeric Impact values 1..5 in C5:G5; displayed cleanly)
    ws2["B5"].value = "Likelihood \\ Impact"
    ws2["B5"].font = HEADER_FONT
    ws2["B5"].fill = HEADER_FILL
    ws2["B5"].alignment = Alignment(horizontal="center", vertical="center")
    ws2["B5"].border = MEDIUM_BOX_BORDER
    ws2.row_dimensions[5].height = 32

    for offset, (imp_num, imp_label) in enumerate(impact_labels):
        col_i = 3 + offset  # C..G
        c = ws2.cell(row=5, column=col_i, value=imp_num)
        c.number_format = f'0" - {imp_label.splitlines()[1]}"'
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = MEDIUM_BOX_BORDER

    # Store numeric Likelihood in hidden-friendly helper or formatted number in B6:B10
    lik_texts = {5: "Almost Certain", 4: "Likely", 3: "Possible", 2: "Unlikely", 1: "Rare"}
    for row_offset, (lik_num, _) in enumerate(likelihood_labels):
        r = 6 + row_offset
        ws2.row_dimensions[r].height = 28
        lc = ws2.cell(row=r, column=2, value=lik_num)
        lc.number_format = f'0" - {lik_texts[lik_num]}"'
        lc.font = SUBHEADER_FONT
        lc.fill = SUBHEADER_FILL
        lc.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        lc.border = MEDIUM_BOX_BORDER

        for col_offset in range(5):
            c_idx = 3 + col_offset
            col_let = get_column_letter(c_idx)
            score_val = lik_num * (col_offset + 1)
            cell = ws2.cell(row=r, column=c_idx, value=f"=$B{r}*{col_let}$5")
            cell.border = MEDIUM_BOX_BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center")
            rating = score_to_rating(score_val)
            cell.fill, cell.font = RATING_STYLES[rating]

    # --- Right Matrix: 5x5 Inherent Risk Distribution Heatmap (I4:N10) ---
    ws2.merge_cells("I4:N4")
    ws2["I4"].value = "Inherent Risk Distribution Heatmap (Risk Count per Cell)"
    ws2["I4"].font = SECTION_FONT

    ws2["I5"].value = "Likelihood \\ Impact"
    ws2["I5"].font = HEADER_FONT
    ws2["I5"].fill = HEADER_FILL
    ws2["I5"].alignment = Alignment(horizontal="center", vertical="center")
    ws2["I5"].border = MEDIUM_BOX_BORDER

    for offset, (imp_num, imp_label) in enumerate(impact_labels):
        col_i = 10 + offset  # J..N
        c = ws2.cell(row=5, column=col_i, value=imp_num)
        c.number_format = f'0" - {imp_label.splitlines()[1]}"'
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = MEDIUM_BOX_BORDER

    # Build lookup of counts to apply muted tint where count > 0
    cell_counts: dict[tuple[int, int], int] = {}
    for item in RISK_DATA:
        key = (item[4], item[5])
        cell_counts[key] = cell_counts.get(key, 0) + 1

    for row_offset, (lik_num, _) in enumerate(likelihood_labels):
        r = 6 + row_offset
        lc = ws2.cell(row=r, column=9, value=lik_num)
        lc.number_format = f'0" - {lik_texts[lik_num]}"'
        lc.font = SUBHEADER_FONT
        lc.fill = SUBHEADER_FILL
        lc.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        lc.border = MEDIUM_BOX_BORDER

        for col_offset in range(5):
            imp_num = col_offset + 1
            c_idx = 10 + col_offset
            col_let = get_column_letter(c_idx)
            formula = f"=COUNTIFS('Risk Register'!$E$2:$E${last_row}, $I{r}, 'Risk Register'!$F$2:$F${last_row}, {col_let}$5)"
            cell = ws2.cell(row=r, column=c_idx, value=formula)
            cell.border = MEDIUM_BOX_BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.number_format = '#,##0;(#,##0);"-"'
            cnt = cell_counts.get((lik_num, imp_num), 0)
            if cnt > 0:
                rating = score_to_rating(lik_num * imp_num)
                cell.fill, cell.font = RATING_STYLES[rating]
            else:
                cell.fill = PatternFill("solid", fgColor="F8FAFC")
                cell.font = Font(name="Calibri", size=10, color="94A3B8")

    # --- Section 2: Risk Tier Summary using COUNTIF / COUNTIFS (B13:G19) ---
    ws2.merge_cells("B13:G13")
    ws2["B13"].value = "Risk Distribution Summary (Inherent vs. Target Residual)"
    ws2["B13"].font = SECTION_FONT
    ws2.row_dimensions[13].height = 24

    sum_headers = [
        "Risk Rating",
        "Score Band",
        "Inherent Count",
        "Inherent %",
        "Residual Count",
        "Residual %",
    ]
    ws2.row_dimensions[14].height = 26
    for idx_h, h_text in enumerate(sum_headers, start=2):
        hc = ws2.cell(row=14, column=idx_h, value=h_text)
        hc.font = HEADER_FONT
        hc.fill = HEADER_FILL
        hc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        hc.border = THIN_BORDER

    tier_defs = [
        ("Critical", "16 - 25", f"=COUNTIFS('Risk Register'!$O$2:$O${last_row}, \">=16\")"),
        ("High", "10 - 15", f"=COUNTIFS('Risk Register'!$O$2:$O${last_row}, \">=10\", 'Risk Register'!$O$2:$O${last_row}, \"<=15\")"),
        ("Medium", "5 - 9", f"=COUNTIFS('Risk Register'!$O$2:$O${last_row}, \">=5\", 'Risk Register'!$O$2:$O${last_row}, \"<=9\")"),
        ("Low", "1 - 4", f"=COUNTIFS('Risk Register'!$O$2:$O${last_row}, \"<=4\")"),
    ]
    for offset, (tier, band, res_formula) in enumerate(tier_defs):
        r = 15 + offset
        ws2.row_dimensions[r].height = 22
        c_tier = ws2.cell(row=r, column=2, value=tier)
        c_tier.fill, c_tier.font = RATING_STYLES[tier]
        c_tier.alignment = Alignment(horizontal="center", vertical="center")
        c_tier.border = THIN_BORDER

        c_band = ws2.cell(row=r, column=3, value=band)
        c_band.font = BODY_FONT
        c_band.alignment = Alignment(horizontal="center", vertical="center")
        c_band.border = THIN_BORDER

        c_inh = ws2.cell(row=r, column=4, value=f"=COUNTIF('Risk Register'!$H$2:$H${last_row}, B{r})")
        c_inh.font = BOLD_BODY_FONT
        c_inh.alignment = Alignment(horizontal="center", vertical="center")
        c_inh.border = THIN_BORDER

        c_inh_pct = ws2.cell(row=r, column=5, value=f"=D{r}/$D$19")
        c_inh_pct.font = BODY_FONT
        c_inh_pct.number_format = "0.0%"
        c_inh_pct.alignment = Alignment(horizontal="center", vertical="center")
        c_inh_pct.border = THIN_BORDER

        c_res = ws2.cell(row=r, column=6, value=res_formula)
        c_res.font = BOLD_BODY_FONT
        c_res.alignment = Alignment(horizontal="center", vertical="center")
        c_res.border = THIN_BORDER

        c_res_pct = ws2.cell(row=r, column=7, value=f"=F{r}/$F$19")
        c_res_pct.font = BODY_FONT
        c_res_pct.number_format = "0.0%"
        c_res_pct.alignment = Alignment(horizontal="center", vertical="center")
        c_res_pct.border = THIN_BORDER

    # Total row (row 19)
    ws2.row_dimensions[19].height = 24
    totals = [
        (2, "Total Enterprise Risks", None),
        (3, "1 - 25", None),
        (4, "=SUM(D15:D18)", "0"),
        (5, "=SUM(E15:E18)", "0.0%"),
        (6, "=SUM(F15:F18)", "0"),
        (7, "=SUM(G15:G18)", "0.0%"),
    ]
    for c_i, val, num_fmt in totals:
        tc = ws2.cell(row=19, column=c_i, value=val)
        tc.font = SUBHEADER_FONT
        tc.fill = SUBHEADER_FILL
        tc.alignment = Alignment(horizontal="center", vertical="center")
        tc.border = MEDIUM_BOX_BORDER
        if num_fmt:
            tc.number_format = num_fmt

    # --- Section 3: Remediation Status & Portfolio KPIs (I13:N20) ---
    ws2.merge_cells("I13:N13")
    ws2["I13"].value = "Remediation Status & Portfolio Risk Reduction KPIs"
    ws2["I13"].font = SECTION_FONT

    stat_headers = ["Remediation Status", "Risk Count", "Share %"]
    for offset, h_text in enumerate(stat_headers):
        hc = ws2.cell(row=14, column=9 + offset, value=h_text)
        hc.font = HEADER_FONT
        hc.fill = HEADER_FILL
        hc.alignment = Alignment(horizontal="center", vertical="center")
        hc.border = THIN_BORDER

    for offset, st_label in enumerate(("Open", "In Progress", "Mitigated")):
        r = 15 + offset
        cs = ws2.cell(row=r, column=9, value=st_label)
        cs.fill, cs.font = STATUS_STYLES[st_label]
        cs.alignment = Alignment(horizontal="center", vertical="center")
        cs.border = THIN_BORDER

        cc = ws2.cell(row=r, column=10, value=f"=COUNTIF('Risk Register'!$P$2:$P${last_row}, I{r})")
        cc.font = BOLD_BODY_FONT
        cc.alignment = Alignment(horizontal="center", vertical="center")
        cc.border = THIN_BORDER

        cp = ws2.cell(row=r, column=11, value=f"=J{r}/$J$18")
        cp.font = BODY_FONT
        cp.number_format = "0.0%"
        cp.alignment = Alignment(horizontal="center", vertical="center")
        cp.border = THIN_BORDER

    for c_i, val, fmt in ((9, "Total", None), (10, "=SUM(J15:J17)", "0"), (11, "=SUM(K15:K17)", "0.0%")):
        tc = ws2.cell(row=18, column=c_i, value=val)
        tc.font = SUBHEADER_FONT
        tc.fill = SUBHEADER_FILL
        tc.alignment = Alignment(horizontal="center", vertical="center")
        tc.border = MEDIUM_BOX_BORDER
        if fmt:
            tc.number_format = fmt

    # Portfolio KPI Box (M14:N18)
    ws2.cell(row=14, column=13, value="Portfolio Metric").font = HEADER_FONT
    ws2.cell(row=14, column=13).fill = HEADER_FILL
    ws2.cell(row=14, column=13).alignment = Alignment(horizontal="center", vertical="center")
    ws2.cell(row=14, column=13).border = THIN_BORDER

    ws2.cell(row=14, column=14, value="Value").font = HEADER_FONT
    ws2.cell(row=14, column=14).fill = HEADER_FILL
    ws2.cell(row=14, column=14).alignment = Alignment(horizontal="center", vertical="center")
    ws2.cell(row=14, column=14).border = THIN_BORDER

    kpis = [
        ("Avg Inherent Score", f"=AVERAGE('Risk Register'!$G$2:$G${last_row})", "0.00"),
        ("Avg Residual Score", f"=AVERAGE('Risk Register'!$O$2:$O${last_row})", "0.00"),
        ("Risk Exposure Reduction", "=(N15-N16)/N15", "0.0%"),
        ("Critical Risks Eliminated", "=IF(D15=0,1,(D15-F15)/D15)", "0.0%"),
    ]
    for offset, (k_label, k_formula, k_fmt) in enumerate(kpis):
        r = 15 + offset
        kl = ws2.cell(row=r, column=13, value=k_label)
        kl.font = BODY_FONT
        kl.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        kl.border = THIN_BORDER

        kv = ws2.cell(row=r, column=14, value=k_formula)
        kv.font = BOLD_BODY_FONT
        kv.fill = PatternFill("solid", fgColor=SUBHEADER_BG)
        kv.number_format = k_fmt
        kv.alignment = Alignment(horizontal="center", vertical="center")
        kv.border = THIN_BORDER

    # --- Section 4: Scoring Methodology Legend (B21:N26) ---
    ws2.merge_cells("B21:N21")
    ws2["B21"].value = "Scoring Scale Definitions (FinNova B2B FinTech Risk Appetite)"
    ws2["B21"].font = SECTION_FONT
    ws2.row_dimensions[21].height = 24

    scale_headers = ["Score", "Likelihood Definition", "Impact Definition (Financial / PII / Regulatory / SLA)"]
    ws2.row_dimensions[22].height = 24
    ws2.cell(row=22, column=2, value=scale_headers[0]).font = HEADER_FONT
    ws2.cell(row=22, column=2).fill = HEADER_FILL
    ws2.cell(row=22, column=2).alignment = Alignment(horizontal="center", vertical="center")
    ws2.cell(row=22, column=2).border = THIN_BORDER

    ws2.merge_cells("C22:G22")
    ws2.cell(row=22, column=3, value=scale_headers[1]).font = HEADER_FONT
    ws2.cell(row=22, column=3).fill = HEADER_FILL
    ws2.cell(row=22, column=3).alignment = Alignment(horizontal="center", vertical="center")
    for ci in range(3, 8):
        ws2.cell(row=22, column=ci).border = THIN_BORDER

    ws2.merge_cells("I22:N22")
    ws2.cell(row=22, column=9, value=scale_headers[2]).font = HEADER_FONT
    ws2.cell(row=22, column=9).fill = HEADER_FILL
    ws2.cell(row=22, column=9).alignment = Alignment(horizontal="center", vertical="center")
    for ci in range(9, 15):
        ws2.cell(row=22, column=ci).border = THIN_BORDER

    scale_rows = [
        (5, "Almost Certain (>80% annual probability / continuous exposure)", "Catastrophic: >INR 25 Cr loss, mass PII breach (DPDP max INR 250 Cr), >24h outage"),
        (4, "Likely (50% - 80% probability / multiple times per year)", "Major: INR 2-25 Cr loss, material PII/KYC leak, 8-24h API disruption, regulatory inquiry"),
        (3, "Possible (20% - 50% probability / expected once per year)", "Moderate: INR 50L-2 Cr loss, limited merchant metadata exposure, 2-8h degradation"),
        (2, "Unlikely (5% - 20% probability / once every 2-5 years)", "Minor: INR 10-50L loss, internal non-sensitive data impact, <2h partial degradation"),
        (1, "Rare (<5% probability / exceptional circumstances)", "Insignificant: <INR 10L loss, zero PII impact, negligible operational disruption"),
    ]
    for offset, (sc, l_def, i_def) in enumerate(scale_rows):
        r = 23 + offset
        ws2.row_dimensions[r].height = 22
        sc_cell = ws2.cell(row=r, column=2, value=sc)
        sc_cell.font = BOLD_BODY_FONT
        sc_cell.alignment = Alignment(horizontal="center", vertical="center")
        sc_cell.border = THIN_BORDER

        ws2.merge_cells(start_row=r, start_column=3, end_row=r, end_column=7)
        lc = ws2.cell(row=r, column=3, value=l_def)
        lc.font = BODY_FONT
        lc.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        for ci in range(3, 8):
            ws2.cell(row=r, column=ci).border = THIN_BORDER

        ws2.merge_cells(start_row=r, start_column=9, end_row=r, end_column=14)
        ic = ws2.cell(row=r, column=9, value=i_def)
        ic.font = BODY_FONT
        ic.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        for ci in range(9, 15):
            ws2.cell(row=r, column=ci).border = THIN_BORDER

    ws2_widths = {
        1: 3,
        2: 26,
        3: 19,
        4: 19,
        5: 19,
        6: 19,
        7: 19,
        8: 4,
        9: 25,
        10: 19,
        11: 19,
        12: 19,
        13: 26,
        14: 19,
    }
    for col_i, w in ws2_widths.items():
        ws2.column_dimensions[get_column_letter(col_i)].width = w

    wb.save(output_path)


# ---------------------------------------------------------------------------
# Dataset 2: ISO/IEC 27001:2022 Statement of Applicability & Gap Analysis (25 Controls)
# ---------------------------------------------------------------------------
SOA_DATA = [
    # Theme A.5: Organizational Controls (8)
    (
        "A.5.1",
        "Policies for information security",
        "Yes",
        "Required to establish management direction, governance accountability, and compliance expectations across engineering and corporate teams.",
        "Partially Implemented",
        "Informal Notion/wiki security notes exist, but board-approved, version-controlled InfoSec, Access Control, and IR policies aligned to ISO 27001:2022 and DPDP Act are missing.",
        "Finalize, approve, and publish corporate policies (01-03); distribute via policy portal and record mandatory annual employee acknowledgments.",
        "Day 30 (2026-12-30)",
        "Signed Policy PDFs, Board/CISO Approval Minutes, Staff Read-Receipt Logs (>98%)",
    ),
    (
        "A.5.9",
        "Inventory of information and other associated assets",
        "Yes",
        "Essential to track AWS cloud workloads, RDS databases holding PII, GitHub repos, corporate laptops, and third-party SaaS integrations.",
        "Partially Implemented",
        "Production AWS tags are partially enforced, while dev sandbox accounts, shadow SaaS tools, and data classification owners are tracked manually in spreadsheets.",
        "Deploy AWS Config Aggregator and Okta/corporate-card SaaS discovery; enforce mandatory Owner and DataClassification tags via IaC/SCPs.",
        "Day 60 (2027-01-29)",
        "Live CMDB / AWS Config Inventory Export, Tag Compliance Report (>=98% tagged)",
    ),
    (
        "A.5.18",
        "Access rights",
        "Yes",
        "Mandatory to control provisioning, modification, and timely revocation of employee and contractor privileges across FinNova systems.",
        "Partially Implemented",
        "Quarterly user access certifications are not conducted, and contractor/leaver deprovisioning relies on manual Slack tickets rather than HRIS automation.",
        "Integrate HRIS with Okta for automated Joiner-Mover-Leaver provisioning (<1h termination revocation SLA); execute formal quarterly access reviews.",
        "Day 60 (2027-01-29)",
        "Q1 User Access Review Sign-Offs, HRIS-Okta Offboarding Audit Logs (<1h SLA)",
    ),
    (
        "A.5.19",
        "Information security in supplier relationships",
        "Yes",
        "FinNova relies on external eKYC, credit bureau, payment gateway, and cloud/SaaS vendors handling regulated financial and PII flows.",
        "Not Implemented",
        "Third-party vendors are onboarded without formal security risk assessments, SOC 2/ISO 27001 verification, or DPDP-aligned Data Processing Agreements.",
        "Establish TPRM onboarding gate with vendor risk scoring and SOC 2/ISO review; execute binding DPAs incorporating 6-hour breach notification SLAs.",
        "Day 90 (2027-02-28)",
        "Vendor Risk Register, Completed SIG/SOC 2 Review Memos, Executed DPAs",
    ),
    (
        "A.5.23",
        "Information security for use of cloud services",
        "Yes",
        "FinNova Core API, Ledger DB, and KYC document storage operate 100% on AWS cloud infrastructure (ap-south-1).",
        "Partially Implemented",
        "AWS Shared Responsibility Matrix is undocumented, and AWS Organizations Service Control Policies (SCPs) do not enforce region locks or block public S3 buckets.",
        "Document AWS Shared Responsibility Matrix; deploy AWS Organizations SCPs restricting deployments to India regions and enforcing S3 Block Public Access.",
        "Day 30 (2026-12-30)",
        "AWS Organizations SCP JSON Policies, Shared Responsibility Matrix Sign-Off",
    ),
    (
        "A.5.24",
        "Information security incident management planning and preparation",
        "Yes",
        "Critical for coordinated containment and meeting India CERT-In 6-hour cyber incident reporting and DPDP Sec 8(6) breach intimation laws.",
        "Not Implemented",
        "No formal Incident Response Plan, escalation RACI, or pre-staged regulatory reporting templates exist for CERT-In or the Data Protection Board of India.",
        "Publish Incident Response Policy (03_Incident_Response_Policy.md) with severity tiers, CERT-In 6h workflow, and run first executive tabletop exercise.",
        "Day 30 (2026-12-30)",
        "Approved IR Policy, Pre-Staged CERT-In/DPBI Forms, Tabletop After-Action Report",
    ),
    (
        "A.5.30",
        "ICT readiness for business continuity",
        "Yes",
        "B2B payment orchestration requires high availability, formal RTO/RPO commitments, and resilient recovery during regional disruptions.",
        "Not Implemented",
        "No Business Impact Analysis (BIA), documented RTO/RPO targets, or tested Disaster Recovery failover plan between ap-south-1 (Mumbai) and ap-south-2 (Hyderabad).",
        "Complete BIA establishing RTO <=4h / RPO <=15m; build multi-region DR runbook in ap-south-2 and conduct documented failover validation drill.",
        "Day 90 (2027-02-28)",
        "Approved BIA, DR Architecture Runbook, Q1 DR Failover Test Report",
    ),
    (
        "A.5.34",
        "Privacy and protection of PII",
        "Yes",
        "Mandatory under India Digital Personal Data Protection (DPDP) Act 2023 governing 1.8M end-customer PII records (PAN, bank details, KYC).",
        "Not Implemented",
        "Privacy notice bundles purposes without itemized consent; automated consent withdrawal ledger, DPIA, India DPO appointment, and Data Principal rights portal are absent.",
        "Deploy itemized multilingual consent notice & Consent Ledger; launch Data Principal Rights portal (erasure/grievance); execute DPIA and appoint India DPO.",
        "Day 90 (2027-02-28)",
        "DPIA Report, DPDP Consent Audit Logs, Data Principal Grievance SLA Tracker",
    ),
    # Theme A.6: People Controls (3)
    (
        "A.6.1",
        "Screening",
        "Yes",
        "Pre-employment verification protects sensitive financial transaction pipelines and customer KYC data from insider threats.",
        "Implemented",
        "No material gap; 100% of full-time and contract personnel undergo identity, employment history, education, and criminal background verification before access grant.",
        "Maintain current pre-hire verification workflow and centralize quarterly completeness reconciliations in HRIS.",
        "Ongoing (Maintained)",
        "Third-Party BGV Clearance Certificates Mapped to Active HRIS Roster",
    ),
    (
        "A.6.2",
        "Terms and conditions of employment",
        "Yes",
        "Contractual confidentiality, IP protection, and acceptable use obligations establish enforceable security accountability.",
        "Implemented",
        "No material gap; all employment agreements and vendor contractor SOWs contain binding NDA, confidentiality, and post-employment clauses.",
        "Append annual acknowledgment link to the newly published 01_Information_Security_Policy.md during the next policy cycle.",
        "Ongoing (Maintained)",
        "Executed Employment Contracts, Contractor NDAs, Annual Handbook Sign-Offs",
    ),
    (
        "A.6.3",
        "Information security awareness, education and training",
        "Yes",
        "Continuous workforce training reduces phishing/BEC risk and enforces DPDP privacy handling hygiene across engineering, finance, and ops.",
        "Partially Implemented",
        "Security briefing is conducted only at Day-1 onboarding; recurring role-based secure coding/DPDP training and phishing simulations are absent.",
        "Roll out quarterly LMS security & DPDP modules plus monthly simulated phishing exercises with targeted coaching for high-risk clickers.",
        "Day 60 (2027-01-29)",
        "LMS Completion Dashboard (>=98% target), Monthly Phishing Campaign Metrics",
    ),
    # Theme A.7: Physical Controls (3)
    (
        "A.7.1",
        "Physical security perimeters",
        "Yes",
        "Protects FinNova's Bengaluru corporate office workspace where engineers and finance staff access production consoles and laptops.",
        "Implemented",
        "No material gap; dedicated office suite separated by keycard/biometric doors, CCTV coverage at entry corridors, and building 24/7 security desk.",
        "Maintain annual physical security walkthroughs and retain CCTV footage >=90 days via building management SLA.",
        "Ongoing (Maintained)",
        "Bengaluru Office Floorplan, Biometric Zone Config, Annual Physical Review Log",
    ),
    (
        "A.7.2",
        "Physical entry",
        "Yes",
        "Prevents unauthorized physical access, tailgating, and unescorted visitor presence near corporate devices.",
        "Implemented",
        "No material gap; RFID badge authentication required for all staff, with digital visitor registration, NDA sign-in, and mandatory employee escort.",
        "Continue quarterly reconciliation of active office RFID badges against active HRIS employee/contractor roster.",
        "Ongoing (Maintained)",
        "RFID Access Logs, Digital Visitor Logbook, Quarterly Badge Audit Record",
    ),
    (
        "A.7.11",
        "Supporting utilities",
        "No",
        "Excluded (Not Applicable): FinNova operates 100% cloud-native on AWS (ap-south-1) with zero on-premises server rooms or data centers; utility redundancy (power, HVAC, UPS) is inherited from AWS.",
        "Not Applicable",
        "Not Applicable — physical utility infrastructure is fully managed by AWS under the Shared Responsibility Model.",
        "Verify AWS ISO/IEC 27001 and SOC 2 Type II compliance reports annually via AWS Artifact to validate inherited physical/utility controls.",
        "N/A (Excluded)",
        "AWS Artifact ISO 27001 Certificate & SOC 2 Type II Bridge Letter (Annual Review)",
    ),
    # Theme A.8: Technological Controls (11)
    (
        "A.8.1",
        "User endpoint devices",
        "Yes",
        "Developer and finance laptops access AWS, GitHub, and merchant portals containing sensitive PII and financial configuration.",
        "Partially Implemented",
        "82% of corporate MacBooks are managed via MDM with encryption and EDR, while 18% of external contractor devices lack MDM posture enforcement.",
        "Mandate MDM enrollment (Kandji/Intune), FileVault/BitLocker, and CrowdStrike EDR verified via Okta Device Trust prior to VPN/GitHub/AWS login.",
        "Day 60 (2027-01-29)",
        "MDM Compliance Report (100% FDE/EDR), Okta Device Trust Policy Screenshot",
    ),
    (
        "A.8.2",
        "Privileged access rights",
        "Yes",
        "Administrative privileges over AWS production, RDS PostgreSQL ledger, and EKS clusters carry severe integrity and breach impact.",
        "Partially Implemented",
        "12 platform and backend engineers hold standing db_admin / cluster-admin rights rather than time-bound Just-in-Time elevation.",
        "Implement JIT privileged access workflow (IAM Identity Center / Teleport) with ticket linkage, 4-hour max session TTL, and session recording.",
        "Day 60 (2027-01-29)",
        "JIT Access Policy Config, Zero Standing Prod Admin Screenshot, Session Logs",
    ),
    (
        "A.8.5",
        "Secure authentication",
        "Yes",
        "Strong authentication prevents credential compromise across cloud control planes, code repositories, and admin dashboards.",
        "Partially Implemented",
        "Google Workspace and GitHub enforce MFA, but 14 legacy AWS IAM users lack MFA and CI/CD pipelines rely on static long-lived IAM keys.",
        "Enforce FIDO2/TOTP MFA on 100% of AWS IAM users and root account; migrate all engineers to Okta SSO and CI/CD to OIDC short-lived tokens.",
        "Day 30 (2026-12-30)",
        "AWS IAM Credential Report (0% non-MFA users, 0 active static keys)",
    ),
    (
        "A.8.8",
        "Management of technical vulnerabilities",
        "Yes",
        "Public-facing B2B Payment Orchestration APIs and containerized microservices face continuous automated scanning and CVE exploitation.",
        "Not Implemented",
        "No formal vulnerability patching SLAs exist; container images and npm/PyPI dependencies are not blocked on Critical/High CVEs in CI/CD.",
        "Deploy Trivy/Snyk SCA and AWS Inspector; enforce remediation SLAs (Critical 48h, High 7d, Medium 30d); schedule quarterly OWASP API Top 10 pentest.",
        "Day 60 (2027-01-29)",
        "Vulnerability SLA Policy, CI/CD Gate Config, External Pentest Report & Retest",
    ),
    (
        "A.8.9",
        "Configuration management",
        "Yes",
        "Cloud misconfigurations (notably public S3 buckets and overly permissive Security Groups) represent FinNova's fastest breach pathway.",
        "Partially Implemented",
        "Terraform IaC manages core VPC/EKS builds, but manual console overrides cause configuration drift on S3 buckets and IAM policies without auto-remediation.",
        "Enable AWS Config conformance packs + Security Hub CIS AWS Benchmark; deploy automated Lambda/EventBridge remediation for S3 public ACLs.",
        "Day 30 (2026-12-30)",
        "AWS Security Hub CIS Score (>=90%), AWS Config Auto-Remediation Rules",
    ),
    (
        "A.8.12",
        "Data leakage prevention",
        "Yes",
        "Prevents unauthorized exfiltration or unintended exposure of PAN, Aadhaar-masked tokens, and bank account data across SaaS and non-prod.",
        "Not Implemented",
        "Production RDS snapshots are restored unmasked into staging/QA; Google Workspace and corporate endpoints lack automated DLP rules for PII patterns.",
        "Build automated PII tokenization pipeline prior to staging refresh; activate Google Workspace & endpoint DLP policies blocking external PAN/bank sharing.",
        "Day 90 (2027-02-28)",
        "Staging Masking CI Script & Test Output, Google Workspace DLP Rule Exports",
    ),
    (
        "A.8.13",
        "Information backup",
        "Yes",
        "Protects financial ledger integrity and transaction auditability against ransomware encryption, accidental deletion, or region failure.",
        "Partially Implemented",
        "Automated daily RDS snapshots run in ap-south-1, but lack immutable Vault Lock (WORM), cross-region India DR copies, and documented restore tests.",
        "Enable AWS Backup Vault Lock (WORM) with encrypted cross-region replication to ap-south-2; execute and document quarterly backup restoration tests.",
        "Day 90 (2027-02-28)",
        "AWS Backup Vault Lock Config, Cross-Region Replication Logs, Restore Test Evidence",
    ),
    (
        "A.8.15",
        "Logging",
        "Yes",
        "Mandated for forensic reconstruction and India CERT-In 2022 Directions requiring 180-day rolling log retention within India and NTP sync.",
        "Partially Implemented",
        "AWS CloudTrail is enabled, but application/DB/WAF logs are fragmented, retained <90 days, and lack centralized tamper-evident storage and NTP drift alerts.",
        "Consolidate CloudTrail, EKS, RDS, and WAF logs into centralized ap-south-1 S3 Object Lock bucket (180+ days); enforce Amazon Time Sync NTP across nodes.",
        "Day 30 (2026-12-30)",
        "S3 Object Lock Lifecycle Config (180d), NTP Sync Verification, SIEM Ingestion Log",
    ),
    (
        "A.8.20",
        "Networks security",
        "Yes",
        "Secures payment API traffic and isolates production RDS databases and EKS worker nodes from public internet exposure.",
        "Implemented",
        "No material gap; RDS and EKS nodes reside in private VPC subnets behind NAT/ALB with AWS WAF managed rules and strict Security Group ingress rules.",
        "Maintain quarterly Security Group & NACLs audit via AWS Firewall Manager; enforce EKS pod-to-pod NetworkPolicies.",
        "Ongoing (Maintained)",
        "AWS VPC Topology Diagram, WAF Rule Export, Security Group Review Sign-Off",
    ),
    (
        "A.8.24",
        "Use of cryptography",
        "Yes",
        "Protects PII and financial payloads at rest and in transit per ISO 27001, DPDP Sec 8(5) safeguards, and RBI/payment standards.",
        "Implemented",
        "No material gap; AES-256 KMS encryption enabled on RDS/S3/EBS, TLS 1.2+/1.3 enforced on ALBs/APIs via ACM, and secrets migrated to AWS Secrets Manager.",
        "Maintain automated 90-day secret rotation and annual KMS key policy review.",
        "Ongoing (Maintained)",
        "KMS Key Policies, SSL Labs Grade-A Scan, AWS Secrets Manager Rotation Logs",
    ),
    (
        "A.8.32",
        "Change management",
        "Yes",
        "Ensures all code and infrastructure changes to the payment platform are peer-reviewed, tested, and traceable before production deployment.",
        "Implemented",
        "No material gap; GitHub protected main branches enforce PR peer review, automated unit tests, and Terraform plan/apply approval workflows.",
        "Maintain change log correlation with Jira release tickets for quarterly internal audit sampling.",
        "Ongoing (Maintained)",
        "GitHub Branch Protection Settings, Sample PR Approvals & Terraform Apply Logs",
    ),
]


def build_soa_workbook(output_path: Path) -> None:
    """Create deliverables/ISO27001_SoA_Gap_Analysis.xlsx with live formulas."""
    wb = Workbook()

    # -----------------------------------------------------------------------
    # Sheet 1: SoA & Gap Analysis
    # -----------------------------------------------------------------------
    ws = wb.active
    ws.title = "SoA & Gap Analysis"
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "Control ID",
        "Control Title",
        "Applicable (Yes/No)",
        "Justification",
        "Current Implementation Status",
        "Gap Description",
        "Remediation Action",
        "Target Date",
        "Evidence Required",
    ]
    style_range_header(ws, 1, headers)

    for idx, row_tuple in enumerate(SOA_DATA, start=2):
        row_bg = PatternFill("solid", fgColor=ZEBRA_BG if idx % 2 == 1 else "FFFFFF")
        status_val = row_tuple[4]

        for col_idx, val in enumerate(row_tuple, start=1):
            cell = ws.cell(row=idx, column=col_idx, value=val)
            cell.border = THIN_BORDER
            cell.font = BOLD_BODY_FONT if col_idx == 1 else BODY_FONT
            cell.fill = row_bg
            if col_idx in (1, 3, 5, 8):
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        # Color-code Applicable Yes/No and Implementation Status
        app_cell = ws.cell(row=idx, column=3)
        if row_tuple[2] == "Yes":
            app_cell.fill = PatternFill("solid", fgColor=SOFT_GREEN_BG)
            app_cell.font = Font(name="Calibri", size=10, bold=True, color=SOFT_GREEN_FG)
        else:
            app_cell.fill = PatternFill("solid", fgColor=SOFT_GRAY_BG)
            app_cell.font = Font(name="Calibri", size=10, bold=True, color=SOFT_GRAY_FG)

        st_cell = ws.cell(row=idx, column=5)
        st_cell.fill, st_cell.font = STATUS_STYLES[status_val]

    last_row = 1 + len(SOA_DATA)  # Row 26
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:I{last_row}"

    apply_text_conditional_formatting(
        ws,
        f"E2:E{last_row}",
        {k: STATUS_STYLES[k] for k in ("Implemented", "Partially Implemented", "Not Implemented", "Not Applicable")},
    )

    fixed_widths = {
        1: 12,  # Control ID
        2: 34,  # Control Title
        3: 16,  # Applicable
        4: 40,  # Justification
        5: 22,  # Current Status
        6: 42,  # Gap Description
        7: 44,  # Remediation Action
        8: 20,  # Target Date
        9: 38,  # Evidence Required
    }
    col_widths = auto_fit_columns(ws, fixed_widths=fixed_widths)
    adjust_wrapped_row_heights(ws, 2, last_row, col_widths)

    # -----------------------------------------------------------------------
    # Sheet 2: Gap Summary & Readiness
    # -----------------------------------------------------------------------
    ws2 = wb.create_sheet(title="Gap Summary & Readiness")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:I1")
    banner = ws2["A1"]
    banner.value = "FinNova Cloud Pvt. Ltd. — ISO/IEC 27001:2022 SoA & Readiness Dashboard"
    banner.font = TITLE_FONT
    banner.fill = HEADER_FILL
    banner.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[1].height = 34

    ws2.merge_cells("A2:I2")
    sub = ws2["A2"]
    sub.value = "25 Key Annex A Controls Assessed Across Organizational (A.5), People (A.6), Physical (A.7) & Technological (A.8) Themes"
    sub.font = SUBTITLE_FONT
    sub.fill = PatternFill("solid", fgColor=SLATE_HEADER)
    sub.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[2].height = 22

    # --- Section 1: Overall Compliance Readiness KPIs (B4:D12) ---
    ws2.merge_cells("B4:D4")
    ws2["B4"].value = "Overall Compliance Readiness Summary"
    ws2["B4"].font = SECTION_FONT
    ws2.row_dimensions[4].height = 24

    for ci, title in ((2, "Compliance Metric"), (3, "Count / Value"), (4, "Notes")):
        hc = ws2.cell(row=5, column=ci, value=title)
        hc.font = HEADER_FONT
        hc.fill = HEADER_FILL
        hc.alignment = Alignment(horizontal="center", vertical="center")
        hc.border = THIN_BORDER
    ws2.row_dimensions[5].height = 26

    soa_ref = f"'SoA & Gap Analysis'"
    overall_rows = [
        ("Total Controls Evaluated", f"=COUNTA({soa_ref}!$A$2:$A${last_row})", "0", "25 key Annex A controls scoped", None),
        ("Applicable Controls (Yes)", f"=COUNTIF({soa_ref}!$C$2:$C${last_row}, \"Yes\")", "0", "Denominator for readiness scoring", None),
        ("Excluded / N/A Controls (No)", f"=COUNTIF({soa_ref}!$C$2:$C${last_row}, \"No\")", "0", "A.7.11 inherited from AWS ap-south-1", "Not Applicable"),
        ("Implemented", f"=COUNTIFS({soa_ref}!$C$2:$C${last_row}, \"Yes\", {soa_ref}!$E$2:$E${last_row}, \"Implemented\")", "0", "Controls operating effectively", "Implemented"),
        ("Partially Implemented", f"=COUNTIFS({soa_ref}!$C$2:$C${last_row}, \"Yes\", {soa_ref}!$E$2:$E${last_row}, \"Partially Implemented\")", "0", "Controls with documented/technical gaps", "Partially Implemented"),
        ("Not Implemented", f"=COUNTIFS({soa_ref}!$C$2:$C${last_row}, \"Yes\", {soa_ref}!$E$2:$E${last_row}, \"Not Implemented\")", "0", "Priority build items in 90-day plan", "Not Implemented"),
        ("Strict Full Compliance %", "=C9/C7", "0.0%", "Implemented / Applicable Controls", None),
        ("Weighted Readiness Score %", "=(C9+0.5*C10)/C7", "0.0%", "(Implemented + 0.5 x Partial) / Applicable", None),
    ]
    for offset, (label, formula, fmt, note, style_key) in enumerate(overall_rows):
        r = 6 + offset
        ws2.row_dimensions[r].height = 22
        c1 = ws2.cell(row=r, column=2, value=label)
        c1.font = BOLD_BODY_FONT if offset >= 6 else BODY_FONT
        c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        c1.border = THIN_BORDER
        if style_key:
            c1.fill, c1.font = STATUS_STYLES[style_key]
        elif offset >= 6:
            c1.fill = SUBHEADER_FILL

        c2 = ws2.cell(row=r, column=3, value=formula)
        c2.font = BOLD_BODY_FONT
        c2.number_format = fmt
        c2.alignment = Alignment(horizontal="center", vertical="center")
        c2.border = THIN_BORDER
        if offset >= 6:
            c2.fill = SUBHEADER_FILL

        c3 = ws2.cell(row=r, column=4, value=note)
        c3.font = BODY_FONT
        c3.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        c3.border = THIN_BORDER

    # --- Section 2: 30-60-90 Day Remediation Distribution (F4:I10) ---
    ws2.merge_cells("F4:I4")
    ws2["F4"].value = "Remediation Target Horizon (All 25 Controls)"
    ws2["F4"].font = SECTION_FONT

    for offset, title in enumerate(("Remediation Window", "Control Count", "Share of Total", "Focus Objective")):
        hc = ws2.cell(row=5, column=6 + offset, value=title)
        hc.font = HEADER_FONT
        hc.fill = HEADER_FILL
        hc.alignment = Alignment(horizontal="center", vertical="center")
        hc.border = THIN_BORDER

    horizon_rows = [
        ("Day 30 (2026-12-30)", f"=COUNTIF({soa_ref}!$H$2:$H${last_row}, \"Day 30*\")", "Quick Wins: Policies, AWS MFA, S3 SCPs, CERT-In IR"),
        ("Day 60 (2027-01-29)", f"=COUNTIF({soa_ref}!$H$2:$H${last_row}, \"Day 60*\")", "Core Controls: Access Reviews, JIT, MDM/EDR, AppSec"),
        ("Day 90 (2027-02-28)", f"=COUNTIF({soa_ref}!$H$2:$H${last_row}, \"Day 90*\")", "Statutory & Resilience: DPDP Portal, TPRM, DLP, DR"),
        ("Ongoing / N/A", f"=COUNTIF({soa_ref}!$H$2:$H${last_row}, \"Ongoing*\")+COUNTIF({soa_ref}!$H$2:$H${last_row}, \"N/A*\")", "Maintained baseline + AWS-inherited exclusion"),
    ]
    for offset, (win, formula, obj) in enumerate(horizon_rows):
        r = 6 + offset
        cw = ws2.cell(row=r, column=6, value=win)
        cw.font = BOLD_BODY_FONT
        cw.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        cw.border = THIN_BORDER

        cc = ws2.cell(row=r, column=7, value=formula)
        cc.font = BOLD_BODY_FONT
        cc.alignment = Alignment(horizontal="center", vertical="center")
        cc.border = THIN_BORDER

        cp = ws2.cell(row=r, column=8, value=f"=G{r}/$G$10")
        cp.font = BODY_FONT
        cp.number_format = "0.0%"
        cp.alignment = Alignment(horizontal="center", vertical="center")
        cp.border = THIN_BORDER

        co = ws2.cell(row=r, column=9, value=obj)
        co.font = BODY_FONT
        co.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        co.border = THIN_BORDER

    for c_i, val, fmt in (
        (6, "Total Controls Scheduled", None),
        (7, "=SUM(G6:G9)", "0"),
        (8, "=SUM(H6:H9)", "0.0%"),
        (9, "Target Readiness by Day 90: 100.0%", None),
    ):
        tc = ws2.cell(row=10, column=c_i, value=val)
        tc.font = SUBHEADER_FONT
        tc.fill = SUBHEADER_FILL
        tc.alignment = Alignment(horizontal="center" if c_i in (7, 8) else "left", vertical="center", indent=0 if c_i in (7, 8) else 1)
        tc.border = MEDIUM_BOX_BORDER
        if fmt:
            tc.number_format = fmt

    # --- Section 3: Readiness Breakdown by ISO 27001:2022 Annex A Theme (B16:I21) ---
    ws2.merge_cells("B16:I16")
    ws2["B16"].value = "ISO/IEC 27001:2022 Readiness Breakdown by Annex A Theme"
    ws2["B16"].font = SECTION_FONT
    ws2.row_dimensions[16].height = 24

    theme_headers = [
        "Annex A Theme",
        "Prefix",
        "Assessed",
        "Applicable",
        "Implemented",
        "Partially Impl.",
        "Not Impl.",
        "Weighted Readiness %",
    ]
    ws2.row_dimensions[17].height = 28
    for offset, h_text in enumerate(theme_headers):
        hc = ws2.cell(row=17, column=2 + offset, value=h_text)
        hc.font = HEADER_FONT
        hc.fill = HEADER_FILL
        hc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        hc.border = THIN_BORDER

    themes = [
        ("A.5 Organizational Controls", "A.5.*"),
        ("A.6 People Controls", "A.6.*"),
        ("A.7 Physical Controls", "A.7.*"),
        ("A.8 Technological Controls", "A.8.*"),
    ]
    for offset, (t_name, prefix) in enumerate(themes):
        r = 18 + offset
        ws2.row_dimensions[r].height = 24
        cn = ws2.cell(row=r, column=2, value=t_name)
        cn.font = BOLD_BODY_FONT
        cn.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        cn.border = THIN_BORDER

        cp = ws2.cell(row=r, column=3, value=prefix)
        cp.font = BODY_FONT
        cp.alignment = Alignment(horizontal="center", vertical="center")
        cp.border = THIN_BORDER

        formulas = [
            f"=COUNTIF({soa_ref}!$A$2:$A${last_row}, C{r})",
            f"=COUNTIFS({soa_ref}!$A$2:$A${last_row}, C{r}, {soa_ref}!$C$2:$C${last_row}, \"Yes\")",
            f"=COUNTIFS({soa_ref}!$A$2:$A${last_row}, C{r}, {soa_ref}!$C$2:$C${last_row}, \"Yes\", {soa_ref}!$E$2:$E${last_row}, \"Implemented\")",
            f"=COUNTIFS({soa_ref}!$A$2:$A${last_row}, C{r}, {soa_ref}!$C$2:$C${last_row}, \"Yes\", {soa_ref}!$E$2:$E${last_row}, \"Partially Implemented\")",
            f"=COUNTIFS({soa_ref}!$A$2:$A${last_row}, C{r}, {soa_ref}!$C$2:$C${last_row}, \"Yes\", {soa_ref}!$E$2:$E${last_row}, \"Not Implemented\")",
            f"=IF(E{r}=0, 0, (F{r}+0.5*G{r})/E{r})",
        ]
        for f_offset, f_str in enumerate(formulas):
            c_idx = 4 + f_offset
            fc = ws2.cell(row=r, column=c_idx, value=f_str)
            fc.font = BOLD_BODY_FONT if c_idx == 9 else BODY_FONT
            fc.alignment = Alignment(horizontal="center", vertical="center")
            fc.border = THIN_BORDER
            if c_idx == 9:
                fc.number_format = "0.0%"
                fc.fill = SUBHEADER_FILL

    # Theme total row (row 22)
    ws2.row_dimensions[22].height = 24
    theme_totals = [
        (2, "Total Across All 4 Themes", None),
        (3, "A.5 - A.8", None),
        (4, "=SUM(D18:D21)", "0"),
        (5, "=SUM(E18:E21)", "0"),
        (6, "=SUM(F18:F21)", "0"),
        (7, "=SUM(G18:G21)", "0"),
        (8, "=SUM(H18:H21)", "0"),
        (9, "=(F22+0.5*G22)/E22", "0.0%"),
    ]
    for c_i, val, fmt in theme_totals:
        tc = ws2.cell(row=22, column=c_i, value=val)
        tc.font = SUBHEADER_FONT
        tc.fill = SUBHEADER_FILL
        tc.alignment = Alignment(horizontal="center" if c_i >= 3 else "left", vertical="center", indent=0 if c_i >= 3 else 1)
        tc.border = MEDIUM_BOX_BORDER
        if fmt:
            tc.number_format = fmt

    ws2_widths = {
        1: 3,
        2: 32,
        3: 15,
        4: 45,
        5: 14,
        6: 26,
        7: 16,
        8: 16,
        9: 54,
    }
    for col_i, w in ws2_widths.items():
        ws2.column_dimensions[get_column_letter(col_i)].width = w

    wb.save(output_path)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    deliverables_dir = repo_root / "deliverables"
    deliverables_dir.mkdir(parents=True, exist_ok=True)

    risk_register_path = deliverables_dir / "FinNova_Risk_Register.xlsx"
    soa_path = deliverables_dir / "ISO27001_SoA_Gap_Analysis.xlsx"

    build_risk_register_workbook(risk_register_path)
    build_soa_workbook(soa_path)
    print(f"Generated: {risk_register_path}")
    print(f"Generated: {soa_path}")


if __name__ == "__main__":
    main()
