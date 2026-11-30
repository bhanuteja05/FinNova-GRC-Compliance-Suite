# Executive Cybersecurity & Privacy Gap Assessment Report

**Prepared For:** Chief Executive Officer, Board Audit & Risk Committee — **FinNova Cloud Pvt. Ltd.**  
**Prepared By:** Principal GRC Consultant | **Assessment Date:** `2026-11-30` | **Classification:** Confidential — Board Summary  
**Scope:** FinNova Core Payment API, Merchant Portal, AWS Infrastructure (`ap-south-1`), Bengaluru HQ & 1.8M End-Customer PII Records  
**Benchmark Frameworks:** ISO/IEC 27001:2022 (Annex A) | NIST CSF 2.0 | India DPDP Act, 2023 | CERT-In Directions (2022)

---

## 1. Executive Bottom Line & Readiness Posture

FinNova Cloud Pvt. Ltd. demonstrates solid baseline engineering hygiene in network segmentation, encryption at rest/in transit, and GitHub change control, achieving a **Weighted ISO/IEC 27001:2022 Readiness Score of `52.1%`** (`29.2%` strictly implemented across **24 applicable** controls; `A.7.11` excluded as AWS-inherited). However, **4 Critical** and **6 High** inherent risks (`RSK-001`–`RSK-010`) expose the firm to severe statutory penalties under the **India DPDP Act (up to ₹250 Cr)**, **CERT-In 6-hour non-reporting enforcement**, and enterprise B2B procurement delays. Executing the targeted **90-day remediation program** elevates readiness to **`100.0%`** and lowers average enterprise risk score by **`60.5%`** (from `12.67` to `5.00`), eliminating all Critical risks.

| ISO/IEC 27001:2022 Theme | Assessed | Applicable | Implemented | Partially Impl. | Not Impl. | Weighted Readiness |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A.5 Organizational Controls** | 8 | 8 | 0 | 4 | 4 | **25.0%** |
| **A.6 People Controls** | 3 | 3 | 2 | 1 | 0 | **83.3%** |
| **A.7 Physical Controls** | 3 | 2 | 2 | 0 | 0 | **100.0%** |
| **A.8 Technological Controls** | 11 | 11 | 3 | 6 | 2 | **54.5%** |
| **Total Scoped Posture** | **25** | **24** | **7 (`29.2%`)** | **11 (`45.8%`)** | **6 (`25.0%`)** | **`52.1%`** |

---

## 2. Top Technical Gaps Translated into Business Risk

| Risk ID & Technical Gap | Business, Financial & Regulatory Impact | Key Control Mapping |
| :--- | :--- | :--- |
| **`RSK-002` (Score 25 — Critical):** 14 legacy AWS IAM users lack MFA; CI/CD uses static keys. | Full AWS cloud takeover risk, unauthorized ledger manipulation, and loss of enterprise banking partner trust. | `A.8.5`, `A.8.2` / `PR.AA-01`, `PR.AA-03` |
| **`RSK-001` (Score 20 — Critical):** S3 KYC/export buckets lack org-wide public-block SCPs & drift auto-remediation. | Mass leakage of PAN, Aadhaar-masked KYC PDFs, and transaction statements; triggers **DPDP Sec 8(5) ₹250 Cr ceiling**. | `A.8.9`, `A.5.23` / `PR.DS-01`, `DE.CM-09` |
| **`RSK-003` (Score 20 — Critical):** Bundled privacy notices; missing DPDP itemized consent ledger & erasure workflow. | Statutory enforcement by **DPBI**, invalidation of consent basis, and reputational churn across 120 B2B merchants. | `A.5.34`, `A.5.31` / `GV.OC-03`, `PR.DS-10` |
| **`RSK-004` (Score 16 — Critical):** No CI/CD SAST/SCA/DAST security gates or formal API CVE patching SLAs. | Exploitation of public Payment Orchestration APIs (BOLA/RCE), halting ₹450 Cr/month transaction telemetry. | `A.8.8`, `A.8.25` / `ID.RA-01`, `PR.PS-02` |
| **`RSK-005` (Score 15 — High):** Untested IR plan; fragmented logs <90 days without NTP sync. | Statutory breach of **CERT-In 6-hour reporting & 180-day India log retention** plus **DPDP Sec 8(6) (up to ₹200 Cr)**. | `A.5.24`, `A.8.15` / `RS.MA-01`, `RS.CO-02` |
| **`RSK-006` / `RSK-009` (Scores 15 & 12 — High):** Unvetted eKYC vendors without DPAs; untested single-region RDS backups. | Third-party sub-processor breach liability and >24h outage exposure due to lack of `ap-south-2` immutable DR failover. | `A.5.19`, `A.5.30`, `A.8.13` / `GV.SC-01`, `RC.RP-01` |

---

## 3. 30-60-90 Day Remediation Roadmap

| Phase & Milestone | Target Controls (`17` Gaps) | Key Executive Deliverables & Actions | Projected Readiness |
| :--- | :--- | :--- | :---: |
| **Phase 1: Days 1–30**<br>*Immediate Stabilization*<br>(`By 2026-12-30`) | **6 Controls:** `A.5.1`, `A.5.23`, `A.5.24`, `A.8.5`, `A.8.9`, `A.8.15` | • Publish Board-approved InfoSec, Access Control & IR policies (`FN-POL-001`–`003`).<br>• Enforce FIDO2/TOTP MFA across 100% AWS IAM & migrate CI/CD to OIDC.<br>• Deploy AWS Organizations SCPs (S3 public block + India region lock) & AWS Config.<br>• Centralize 180-day NTP-synced immutable logs (`ap-south-1`) & run CERT-In 6h tabletop. | **`66.7%`**<br>*(Eliminates immediate cloud/IAM breach & CERT-In gaps)* |
| **Phase 2: Days 31–60**<br>*Access & AppSec Rigor*<br>(`By 2027-01-29`) | **6 Controls:** `A.5.9`, `A.5.18`, `A.6.3`, `A.8.1`, `A.8.2`, `A.8.8` | • Replace standing `db_admin`/`cluster-admin` access with 4-hour JIT elevation.<br>• Automate HRIS-to-Okta <1h offboarding & complete Q1 user access certifications.<br>• Enforce 100% MDM/FDE/EDR via Okta Device Trust & automate AWS/SaaS CMDB.<br>• Enforce CI/CD SAST/SCA/DAST gates (48h Critical SLA) & quarterly phishing drills. | **`81.3%`**<br>*(Closes insider privilege, endpoint & API CVE vectors)* |
| **Phase 3: Days 61–90**<br>*DPDP & Resilience*<br>(`By 2027-02-28`) | **5 Controls:** `A.5.19`, `A.5.30`, `A.5.34`, `A.8.12`, `A.8.13` | • Launch DPDP itemized Consent Ledger, Data Principal Rights portal & India DPO.<br>• Operationalize TPRM vendor gating with SOC 2 reviews & 6h-SLA DPAs.<br>• Deploy staging DB PII tokenization & Google Workspace/endpoint DLP rules.<br>• Enable AWS Backup Vault Lock (WORM) & execute live `ap-south-2` DR test (`RTO ≤ 4h`). | **`100.0%`**<br>*(ISO 27001 Stage-1 Audit & DPDP Ready)* |

---

## 4. Board Decision & Resource Ask

Approve immediate execution of **Phase 1 quick wins** (zero incremental software CapEx; utilizes native AWS Organizations, Config, S3 Object Lock, and existing Okta/GitHub tooling) and authorize **Q1 budget allocation** for external OWASP API penetration testing (`A.8.8`), DPDP Consent Management/DPIA advisory (`A.5.34`), and contractor MDM/EDR licensing (`A.8.1`).
