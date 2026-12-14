# FinNova-GRC-Compliance-Suite

[![GRC Validation CI](https://github.com/bhanuteja05/FinNova-GRC-Compliance-Suite/actions/workflows/ci.yml/badge.svg)](https://github.com/bhanuteja05/FinNova-GRC-Compliance-Suite/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![ISO/IEC 27001:2022](https://img.shields.io/badge/ISO%2FIEC%2027001-2022%20Annex%20A-1B365D?style=for-the-badge)
![NIST CSF 2.0](https://img.shields.io/badge/NIST%20CSF-2.0%20Aligned-2C4D75?style=for-the-badge)
![India DPDP Act](https://img.shields.io/badge/India%20DPDP%20Act-2023-C00000?style=for-the-badge)
![CERT-In 2022](https://img.shields.io/badge/CERT--In-6h%20Reporting%20Ready-ED7D31?style=for-the-badge)
![AWS GRC](https://img.shields.io/badge/Cloud-AWS%20ap--south--1-232F3E?style=for-the-badge)
![Python openpyxl](https://img.shields.io/badge/Python-openpyxl%20Automated-70AD47?style=for-the-badge)

> **Enterprise Governance, Risk & Compliance (GRC) Advisory Portfolio** simulating a Big 4 Principal Consultant engagement for **FinNova Cloud Pvt. Ltd.** — an Indian B2B FinTech SaaS platform hosted on AWS (`ap-south-1` Mumbai & `ap-south-2` Hyderabad).

---

## 1. Executive Overview & Business Value

**FinNova Cloud Pvt. Ltd.** operates a B2B Payment Orchestration, Automated Reconciliation, and Ledger API platform serving ~120 enterprise and SMB clients in India, processing ~₹450 Cr/month in transaction telemetry alongside **1.8 million end-customer PII records** (PAN, Aadhaar-masked KYC references, bank account/IFSC details, and GSTIN data).

As FinNova prepares for Series B growth and Tier-1 banking partnerships, enterprise buyers and Indian statutory regulators demand verifiable security governance. This repository delivers a **unified, cross-mapped GRC compliance suite** linking technical AWS/AppSec risks directly to board-level financial/statutory exposure and a **90-day audit-ready remediation roadmap**:

- **Quantifies Cyber & Privacy Risk:** Identifies **15 enterprise risks** (`RSK-001`–`RSK-015`) using a standardized 5×5 methodology, establishing a **`60.5%` average risk reduction path** (`12.67` → `5.00`) and **`100.0%` elimination of Critical risks**.
- **Measures Control Maturity:** Assesses **25 key ISO/IEC 27001:2022 Annex A controls** in a formula-driven Statement of Applicability (SoA), calculating **`52.1%` weighted readiness** (`29.2%` strict implementation) and charting closure to **`100.0%`** across 30-60-90 day milestones.
- **Operationalizes Indian Statutory Mandates:** Bridges **India DPDP Act, 2023** obligations (Sections 5–8 & 11–14, mitigating penalties up to **₹250 Cr**) and **CERT-In April 2022 Directions** (**6-hour cyber incident reporting** + **180-day India log retention** + NTP sync).
- **Automates GRC Reporting:** Generates publication-grade, formula-driven `.xlsx` deliverables via reproducible Python (`openpyxl`) tooling with live `COUNTIF`/`COUNTIFS` dashboards and dynamic conditional formatting.

---

## 2. Scope & Multi-Framework Methodology

### Assessment Scope
| Domain | In-Scope Assets & Processes |
| :--- | :--- |
| **Cloud Infrastructure** | AWS Organizations (`ap-south-1` primary, `ap-south-2` DR), S3 KYC/export buckets, RDS PostgreSQL, EKS, IAM, KMS, CloudTrail, WAF |
| **Applications & SDLC** | `FinNova Core API`, `FinNova Merchant Portal`, GitHub Enterprise repositories, CI/CD pipelines (GitHub Actions) |
| **People & Corporate** | ~85 employees & contractors, Bengaluru HQ (RFID physical perimeters), Okta SSO, Google Workspace, corporate/contractor endpoints |
| **Third-Party Ecosystem** | eKYC API providers, credit bureaus, payment gateways, and analytics SaaS sub-processors |

### Harmonized Framework Architecture
Every risk, control gap, and policy requirement is cross-mapped across four complementary standards:
1. **ISO/IEC 27001:2022 (Annex A):** Primary ISMS certification baseline across Organizational (`A.5`), People (`A.6`), Physical (`A.7`), and Technological (`A.8`) themes.
2. **NIST CSF 2.0:** Outcomes mapped across all six functions, including the **Govern (`GV`)** tier alongside `ID`, `PR`, `DE`, `RS`, and `RC`.
3. **India DPDP Act, 2023:** Itemized consent (`Sec 5–6`), reasonable security safeguards (`Sec 8(5)`), DPBI/Data Principal breach notification (`Sec 8(6)`), retention/erasure (`Sec 8(7)`), and Data Principal rights (`Sec 11–14`).
4. **CERT-In Cyber Security Directions (2022):** Mandatory **6-hour** incident notification under Section 70B(6) of the IT Act, 2000, synchronized NTP clocks, and **180-day** rolling log retention within India.

---

## 3. Quantitative Risk Scoring Matrix (5×5 Likelihood × Impact)

Risks are evaluated as **`Risk Score = Likelihood (1–5) × Impact (1–5)`** across financial loss (INR ₹), customer PII exposure, payment API downtime, and statutory/DPBI liability.

| Likelihood \ Impact | **1 — Insignificant**<br>*(<₹10L, 0 PII)* | **2 — Minor**<br>*(₹10L–50L, <2h)* | **3 — Moderate**<br>*(₹50L–2Cr, 2–8h)* | **4 — Major**<br>*(₹2–25Cr, PII leak)* | **5 — Catastrophic**<br>*(>₹25Cr / DPDP ₹250Cr)* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **5 — Almost Certain** *(>80%/yr)* | 🟡 `5` Medium | 🟠 `10` High | 🟠 `15` High | 🔴 `20` Critical | 🔴 `25` Critical |
| **4 — Likely** *(50–80%/yr)* | 🟢 `4` Low | 🟡 `8` Medium | 🟠 `12` High | 🔴 `16` Critical | 🔴 `20` Critical |
| **3 — Possible** *(20–50%/yr)* | 🟢 `3` Low | 🟡 `6` Medium | 🟡 `9` Medium | 🟠 `12` High | 🟠 `15` High |
| **2 — Unlikely** *(5–20%/yr)* | 🟢 `2` Low | 🟢 `4` Low | 🟡 `6` Medium | 🟡 `8` Medium | 🟠 `10` High |
| **1 — Rare** *(<5%/yr)* | 🟢 `1` Low | 🟢 `2` Low | 🟢 `3` Low | 🟢 `4` Low | 🟡 `5` Medium |

**Risk Appetite Thresholds:**
- 🔴 **Critical (`16–25`):** Unacceptable — requires immediate Phase 1 executive remediation within **≤ 30 days**.
- 🟠 **High (`10–15`):** Elevated — requires formal mitigation plan and closure within **60–90 days**.
- 🟡 **Medium (`5–9`):** Monitored — remediate within normal engineering sprint cycles (**≤ 90 days**) or document compensating controls.
- 🟢 **Low (`1–4`):** Acceptable — monitor during routine quarterly reviews.

---

## 4. Key Findings Summary

### A. ISO/IEC 27001:2022 Statement of Applicability Readiness (`52.1%` Overall)

| Annex A Theme | Assessed | Applicable | Implemented | Partially Impl. | Not Impl. | Weighted Readiness |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A.5 Organizational Controls** | 8 | 8 | 0 | 4 | 4 | **25.0%** |
| **A.6 People Controls** | 3 | 3 | 2 | 1 | 0 | **83.3%** |
| **A.7 Physical Controls** | 3 | 2 *(1 N/A)* | 2 | 0 | 0 | **100.0%** |
| **A.8 Technological Controls** | 11 | 11 | 3 | 6 | 2 | **54.5%** |
| **Total (`25` Controls)** | **25** | **24** | **7 (`29.2%`)** | **11 (`45.8%`)** | **6 (`25.0%`)** | **`52.1%`** |

> *Note: Weighted Readiness = `(Implemented + 0.5 × Partially Implemented) / Applicable`. Control `A.7.11 (Supporting utilities)` is formally excluded (`No`) as FinNova operates 100% cloud-native on AWS with no on-premises data centers.*

### B. Enterprise Risk Register Profile (Inherent vs. Target Residual)

| Risk Rating | Score Band | Inherent Count | Inherent % | Target Residual Count | Target Residual % |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 🔴 **Critical** | `16 – 25` | **4** | `26.7%` | **0** | `0.0%` |
| 🟠 **High** | `10 – 15` | **6** | `40.0%` | **1** | `6.7%` |
| 🟡 **Medium** | `5 – 9` | **4** | `26.7%` | **6** | `40.0%` |
| 🟢 **Low** | `1 – 4` | **1** | `6.7%` | **8** | `53.3%` |
| **Portfolio Average Score** | `1 – 25` | **`12.67`** | — | **`5.00`** | **`-60.5%` Reduction** |

### C. Priority Critical & High Findings

| Risk ID | Finding Summary | Inherent Score | Primary Framework Mapping | Target Window |
| :--- | :--- | :---: | :--- | :--- |
| `RSK-002` | Lack of enforced MFA on 14 AWS IAM users & static CI/CD keys | **25 (Critical)** | `A.8.5`, `A.8.2` \| `PR.AA-01`, `PR.AA-03` | Day 30 (`2026-12-30`) |
| `RSK-001` | AWS S3 KYC/export buckets lack public-block SCPs & drift auto-remediation | **20 (Critical)** | `A.8.9`, `A.5.23` \| `PR.DS-01`, `DE.CM-09` | Day 30 (`2026-12-30`) |
| `RSK-003` | DPDP Act consent bundling & missing Data Principal Rights portal | **20 (Critical)** | `A.5.34`, `A.5.31` \| `GV.OC-03`, `DPDP Sec 5–8` | Day 90 (`2027-02-28`) |
| `RSK-004` | Public Payment APIs deployed without CI/CD SAST/SCA/DAST gates or CVE SLAs | **16 (Critical)** | `A.8.8`, `A.8.25` \| `ID.RA-01`, `PR.PS-02` | Day 60 (`2027-01-29`) |
| `RSK-005` | Untested Incident Response plan & <90-day fragmented logs (CERT-In 6h risk) | **15 (High)** | `A.5.24`, `A.8.15` \| `RS.MA-01`, `CERT-In 2022` | Day 30 (`2026-12-30`) |

---

## 5. Repository Structure & Navigation

```text
FinNova-GRC-Compliance-Suite/
├── README.md                                      # Executive portfolio overview, matrix & repo guide
├── deliverables/
│   ├── FinNova_Risk_Register.xlsx                 # 15-risk register + 5x5 heatmaps & COUNTIF KPIs
│   └── ISO27001_SoA_Gap_Analysis.xlsx             # 25-control ISO 27001:2022 SoA + Readiness dashboard
├── policies/
│   ├── 01_Information_Security_Policy.md          # FN-POL-001: Enterprise ISMS, DPDP & Cloud Governance
│   ├── 02_Access_Control_Policy.md                # FN-POL-002: RBAC, Least Privilege, MFA, AWS IAM & QAR
│   ├── 03_Incident_Response_Policy.md             # FN-POL-003: 6-Phase IR, CERT-In 6h & DPDP Sec 8(6)
│   └── iam_samples/finnova_prod_iam_audit.json    # Sample AWS IAM policies audited against ISO A.8.2/A.8.5
├── reports/
│   └── Executive_Gap_Assessment_Report.md         # 1-page Board summary & 30-60-90 day roadmap
├── scripts/
│   ├── generate_grc_workbooks.py                  # Reproducible openpyxl generator for both .xlsx files
│   └── grc_validator.py                           # GRC-as-Code workbook, statutory clause & IAM auditor
└── tests/
    └── test_finnova_grc.py                        # Automated pytest compliance validation suite
```

### Artifact Guide
- **[Executive Gap Assessment Report](reports/Executive_Gap_Assessment_Report.md):** Start here for a 1-page management summary translating technical control gaps into business/regulatory risk and a phased 30-60-90 day remediation plan.
- **[Enterprise Risk Register (`FinNova_Risk_Register.xlsx`)](deliverables/FinNova_Risk_Register.xlsx):** Contains two sheets (`Risk Register` and `Risk Matrix & Summary`) powered by live Excel formulas (`=E2*F2`, `=IF(...)`, `COUNTIF`, `COUNTIFS`, `AVERAGE`) and Red/Orange/Yellow/Green conditional formatting.
- **[ISO 27001:2022 SoA & Gap Analysis (`ISO27001_SoA_Gap_Analysis.xlsx`)](deliverables/ISO27001_SoA_Gap_Analysis.xlsx):** Contains `SoA & Gap Analysis` (25 controls across `A.5`–`A.8` with justifications, remediation actions, target dates, and audit evidence) and `Gap Summary & Readiness` (`COUNTIF`/`COUNTIFS` metrics by status, theme, and 30-60-90 horizon).
- **Corporate Policy Suite:**
  - [01 — Information Security Policy (`FN-POL-001`)](policies/01_Information_Security_Policy.md)
  - [02 — Access Control Policy (`FN-POL-002`)](policies/02_Access_Control_Policy.md)
  - [03 — Incident Response Policy (`FN-POL-003`)](policies/03_Incident_Response_Policy.md)
- **[Workbook Generator Script (`generate_grc_workbooks.py`)](scripts/generate_grc_workbooks.py):** Clean, modular Python script enabling programmatic reproduction and CI/CD updates of GRC Excel deliverables.

---

## 6. Reproducing the Excel Deliverables

To regenerate both `.xlsx` workbooks cleanly from source:

```bash
# Using pip
pip install openpyxl
python scripts/generate_grc_workbooks.py

# Or using uv (zero global dependencies)
uv run --with openpyxl python scripts/generate_grc_workbooks.py
```

Both workbooks are output to `deliverables/` with auto-fitted column widths, wrapped row heights, freeze panes, auto-filters, conditional formatting, and formula-driven summary dashboards.

---

## 7. Automated GRC-as-Code & IAM Compliance Validation

Run the automated compliance test suite and AWS IAM least-privilege auditor (`scripts/grc_validator.py`) locally or in GitHub Actions CI:

```bash
PYTHONPATH=. pytest -v
python scripts/grc_validator.py
```

This verifies all 15 risks (`RSK-001`–`RSK-015`), all 25 ISO 27001:2022 Annex A controls, mandatory Indian DPDP Act / CERT-In 6-hour clauses across corporate policies, AWS IAM wildcard/MFA rules, and AWS S3/RDS/Security-Group/CloudTrail baselines, outputting [Compliance_Audit_Evidence.md](reports/Compliance_Audit_Evidence.md).
