# FinNova Cloud Pvt. Ltd. — Information Security Policy

## 1. Document Control

| Attribute | Details |
| :--- | :--- |
| **Document ID** | `FN-POL-001` |
| **Policy Title** | Enterprise Information Security Policy |
| **Version** | `1.0` |
| **Owner** | Head of Information Security (CISO) |
| **Approval Authority** | Chief Executive Officer (CEO) & Board Audit/Risk Committee |
| **Approval Date** | `2026-11-30` |
| **Effective Date** | `2026-11-30` |
| **Review Cycle** | Annual (or within 30 days of material regulatory, cloud, or business change) |
| **Classification** | Internal / Audit-Ready |

---

## 2. Purpose

This Information Security Policy establishes FinNova Cloud Pvt. Ltd.’s ("FinNova") enterprise governance framework to protect the confidentiality, integrity, and availability (CIA) of customer financial transaction data, merchant records, end-customer Personally Identifiable Information (PII), and underlying AWS cloud infrastructure. It provides management direction in accordance with **ISO/IEC 27001:2022**, **NIST Cybersecurity Framework (CSF) 2.0**, the **India Digital Personal Data Protection (DPDP) Act, 2023**, and **CERT-In Cyber Security Directions (April 2022)**.

---

## 3. Scope

This policy applies globally to:
- **Personnel:** All full-time employees, part-time staff, executives, interns, and third-party contractors (~85 personnel) operating out of FinNova’s Bengaluru corporate headquarters or remotely.
- **Technology & Data Assets:** All production and non-production AWS cloud environments (`ap-south-1` Mumbai primary and `ap-south-2` Hyderabad DR), `FinNova Core API`, `FinNova Merchant Portal`, RDS PostgreSQL financial ledgers, S3 buckets storing KYC artifacts, GitHub Enterprise repositories, corporate endpoints, and integrated SaaS applications.
- **Third Parties:** All eKYC providers, payment gateways, credit bureaus, analytics SaaS vendors, and sub-processors handling FinNova data.

---

## 4. Policy Statements

### 4.1 Information Security Governance & Risk Management
1. FinNova shall maintain a formal Information Security Management System (ISMS) aligned to **ISO/IEC 27001:2022** and **NIST CSF 2.0** (`GV.OC`, `GV.RM`).
2. Enterprise risks shall be scored using FinNova’s 5×5 Likelihood × Impact methodology, recorded in the central **Enterprise Risk Register** (`RSK-001` through `RSK-015`), and reviewed quarterly by executive leadership.
3. No production system or vendor integration with an unmitigated **Critical** risk (score ≥ 16) may launch without documented CISO and CEO risk acceptance.

### 4.2 Data Classification & DPDP Act 2023 Protection
1. All information assets shall be classified into four tiers: **Restricted (PII/Financial/Keys)**, **Confidential (Internal Business/Contracts)**, **Internal**, and **Public**.
2. Customer PII (PAN, Aadhaar-masked KYC references, bank account numbers, IFSC, contact details) is classified as **Restricted** and must remain hosted within Indian jurisdiction (`ap-south-1` / `ap-south-2`) unless explicitly permitted under Section 16 of the DPDP Act.
3. Collection and processing of personal data shall strictly adhere to **DPDP Act Sections 5–8**: itemized purpose-specific consent, verifiable withdrawal workflows, automated retention/erasure triggers, and Data Protection Impact Assessments (DPIAs) for high-risk processing.
4. Production PII shall never be copied unmasked into staging, QA, or local developer environments (`RSK-008`).

### 4.3 Cloud, Network & Cryptographic Security
1. AWS Organizations Service Control Policies (SCPs) shall enforce Indian region pinning, prohibit public S3 bucket exposure (`RSK-001`), and mandate AWS Config drift detection.
2. All **Restricted** and **Confidential** data must be encrypted at rest (AES-256 via AWS KMS Customer-Managed Keys) and in transit (TLS 1.2+ / TLS 1.3 via AWS ACM).
3. Hardcoded secrets or API keys in GitHub repositories are strictly prohibited; all credentials must reside in AWS Secrets Manager with 90-day automated rotation (`RSK-010`).

### 4.4 Secure Software Development & Vulnerability Management
1. All code and Infrastructure-as-Code (Terraform) changes require peer pull-request review on protected branches (`A.8.32`) plus automated CI/CD SAST, SCA, and secret-scanning checks (`RSK-004`).
2. Identified vulnerabilities must be remediated within strict SLAs: **Critical: 48 hours**, **High: 7 calendar days**, **Medium: 30 calendar days**, and **Low: 90 calendar days**.

### 4.5 Endpoint, Awareness & Third-Party Security
1. Every corporate and contractor endpoint accessing FinNova networks must be enrolled in Mobile Device Management (MDM) with enforced Full-Disk Encryption (FDE), active EDR telemetry, and a 5-minute screen lock (`RSK-012`).
2. All personnel must undergo pre-employment background verification (`A.6.1`) and complete mandatory annual security & DPDP privacy training plus periodic phishing simulations (`A.6.3`).
3. Third-party vendors accessing FinNova systems or PII must pass Third-Party Risk Management (TPRM) security due diligence and execute a binding Data Processing Agreement (DPA) prior to onboarding (`RSK-006`).

### 4.6 Logging, Business Continuity & Incident Reporting
1. Tamper-evident logs (CloudTrail, EKS, RDS, WAF, IdP) shall be retained centrally in India (`ap-south-1` S3 Object Lock) for a rolling minimum of **180 days** with NTP time synchronization per **CERT-In Directions 2022**.
2. Tier-1 payment services shall maintain an **RTO ≤ 4 hours** and **RPO ≤ 15 minutes**, backed by immutable cross-region backups in `ap-south-2` and quarterly DR failover tests (`A.5.30`).

---

## 5. Roles & Responsibilities

| Role | Key Responsibilities |
| :--- | :--- |
| **Chief Executive Officer (CEO)** | Ultimate accountability for enterprise risk appetite; approves corporate policies and resources. |
| **Head of InfoSec (CISO)** | Owns the ISMS, Risk Register, SoA remediation roadmap, security architecture, and audit readiness. |
| **Data Protection Officer (DPO)** | Oversees DPDP Act 2023 compliance, DPIAs, Consent Ledger governance, Data Principal grievances, and DPBI liaison. |
| **VP of Engineering / Cloud Infra** | Enforces secure SDLC, CI/CD vulnerability gates, AWS SCPs, KMS encryption, and DR resilience targets. |
| **Head of People & Legal** | Executes pre-hire BGV, annual security/DPDP training, vendor DPAs, and HRIS-to-IdP JML workflows. |
| **All Personnel & Contractors** | Comply with all security policies, safeguard credentials/endpoints, and report suspected incidents immediately. |

---

## 6. Compliance Mapping

| Standard / Statute | Mapped Clauses / Controls | Policy Alignment Summary |
| :--- | :--- | :--- |
| **ISO/IEC 27001:2022** | Clauses 4–10; Annex A `A.5.1`, `A.5.9`, `A.5.19`, `A.5.23`, `A.5.30`, `A.5.31`, `A.5.34`, `A.6.1–A.6.3`, `A.8.8`, `A.8.9`, `A.8.12`, `A.8.15`, `A.8.24`, `A.8.25`, `A.8.32` | Establishes top-level ISMS governance, cloud controls, vendor TPRM, secure SDLC, cryptography, and continuity requirements. |
| **India DPDP Act, 2023** | Sections 4–6 (Notice & Consent), Section 8(4)–(7) (Reasonable Security Safeguards, Breach Notice, Erasure), Sections 11–14 (Data Principal Rights), Section 16 (Transfers) | Mandates encryption, DLP/masking, itemized consent architecture, India data residency, and breach escalation safeguards (mitigating Section 33 penalties up to ₹250 Cr). |
| **NIST CSF 2.0** | `GV.OC-03`, `GV.RM-01`, `GV.SC-01`, `ID.AM-01`, `ID.RA-01`, `PR.DS-01`, `PR.DS-02`, `PR.PS-02`, `RC.RP-01` | Operationalizes governance, asset inventory, data security, vulnerability patching, and resilience recovery. |
| **CERT-In Directions (2022)** | Section 70B(6) IT Act, 2000 (180-day India log retention, NTP sync, 6-hour reporting) | Mandates synchronized, immutable 180-day log retention in India and incident escalation readiness. |

---

## 7. Non-Compliance & Exceptions

- **Policy Exceptions:** Any business-driven deviation from this policy requires a written Risk Exception Request documenting compensating controls, business justification, and a fixed expiration date (maximum **90 days**). Exceptions require formal sign-off from the **CISO** (and **DPO** if customer PII is impacted).
- **Non-Compliance & Disciplinary Action:** Violations of this policy—including bypassing IAM MFA, disabling EDR/MDM, storing unmasked PII locally, or exposing S3 buckets—will result in immediate access suspension and disciplinary action under the FinNova Employee Code of Conduct, up to and including termination of employment or vendor contract termination and legal recovery.
