# FinNova Cloud Pvt. Ltd. — Incident Response Policy

## 1. Document Control

| Attribute | Details |
| :--- | :--- |
| **Document ID** | `FN-POL-003` |
| **Policy Title** | Cybersecurity & Personal Data Breach Incident Response Policy |
| **Version** | `1.0` |
| **Owner** | Head of Information Security (CISO) & Data Protection Officer (DPO) |
| **Approval Authority** | Chief Executive Officer (CEO) & Board Risk Committee |
| **Approval Date** | `2026-11-30` |
| **Effective Date** | `2026-11-30` |
| **Review Cycle** | Annual (with Semi-Annual Tabletop Exercise validation) |
| **Classification** | Internal / Audit-Ready |

---

## 2. Purpose

This policy establishes a structured, repeatable lifecycle to prepare for, detect, contain, eradicate, recover from, and learn from cybersecurity incidents and personal data breaches. It ensures FinNova Cloud Pvt. Ltd. fulfills statutory Indian dual-track reporting obligations—specifically **CERT-In’s mandatory 6-hour cybersecurity incident reporting window** under Section 70B of the IT Act, 2000, and **Data Protection Board of India (DPBI) / Data Principal breach notifications** under **Section 8(6) of the India DPDP Act, 2023** (`RSK-005`).

---

## 3. Scope

This policy applies to all FinNova Cloud Pvt. Ltd. personnel, contractors, third-party vendors/sub-processors, AWS production/DR cloud infrastructure (`ap-south-1`, `ap-south-2`), corporate endpoints, code repositories, and customer PII/financial transaction workflows.

---

## 4. Policy Statements

### 4.1 Incident Severity Classification

| Severity | Description & Criteria | Initial Response SLA | Executive Escalation |
| :--- | :--- | :--- | :--- |
| **P1 — Critical** | Confirmed/suspected breach of customer PII/financial data, ransomware, root/AWS account compromise, or Tier-1 payment API outage > 30 mins. | **15 minutes** | Immediate (CISO, DPO, CEO, Legal; triggers CERT-In 6h & DPDP Sec 8(6) clock) |
| **P2 — High** | Targeted exploitation attempt on public APIs, confirmed malware on corporate endpoint, unauthorized admin privilege change, or vendor breach alert. | **30 minutes** | Within 2 hours (CISO, VP Engineering, DPO assessment) |
| **P3 — Medium** | Phishing click without credential compromise, isolated policy violation, or suspicious anomalous login blocked by MFA/WAF. | **4 hours** | Daily SOC summary to CISO |
| **P4 — Low** | Commodity port scans, benign false positives, or minor non-PII misconfiguration caught pre-exposure. | **24 hours** | Weekly operational metrics |

### 4.2 Six-Phase Incident Response Lifecycle (NIST SP 800-61 / ISO 27001)
1. **Phase 1 — Preparation:** Maintain up-to-date IR playbooks, designated Computer Security Incident Response Team (CSIRT) on-call rotation, pre-authorized forensics retainer, out-of-band war-room channels, pre-staged CERT-In/DPBI reporting templates, and **semi-annual tabletop exercises** (`A.5.24`).
2. **Phase 2 — Detection & Analysis:** Aggregate CloudTrail, EKS, RDS, WAF, Okta, and CrowdStrike EDR telemetry into FinNova’s centralized SIEM with **180-day immutable India retention** (`ap-south-1` S3 Object Lock) and **NTP time synchronization**. Triage alerts, validate indicators of compromise (IoCs), preserve volatile memory/EBS snapshots for forensic chain-of-custody, and assign severity (`DE.AE-02`).
3. **Phase 3 — Containment:** Execute immediate short-term containment (revoke compromised IAM/Okta sessions, quarantine affected EC2/EKS nodes via isolation Security Groups, block malicious IPs in AWS WAF, revoke exposed API keys) followed by long-term containment while preserving forensic evidence.
4. **Phase 4 — Eradication:** Identify root cause (patch exploited CVEs, rotate all affected KMS/Secrets Manager credentials, rebuild compromised containers from verified golden images, purge persistence mechanisms).
5. **Phase 5 — Recovery:** Restore impacted services from verified clean/immutable AWS Backup Vault Lock snapshots (`A.8.13`), validate system integrity and payment ledger reconciliation, conduct heightened 72-hour post-recovery monitoring, and obtain CISO/VP Engineering sign-off before resuming full traffic (`RC.RP-01`).
6. **Phase 6 — Lessons Learned:** Conduct a blameless Post-Incident Review (PIR) within **5 business days** of P1/P2 closure; update the Enterprise Risk Register, CI/CD security checks, and IR playbooks; track remediation actions to completion (`A.5.27`).

### 4.3 Mandatory India Regulatory & Statutory Reporting (Dual-Track)
1. **Track A — CERT-In 6-Hour Reporting Mandate (IT Act, 2000 Section 70B & April 2022 Directions):**
   - For all reportable cyber incidents (including unauthorized access to IT systems, data breach/leakage, targeted scanning/probing of critical networks, ransomware, supply-chain attacks, and API/cloud service disruption), the CISO and Legal Counsel **shall report the incident to CERT-In (`incident@cert-in.org.in` / designated portal) within 6 hours** of noticing the incident or it being brought to FinNova’s notice.
   - Preliminary submission must proceed even if full root-cause forensics are ongoing, followed by supplemental forensic updates using the preserved 180-day India-resident logs.
2. **Track B — India DPDP Act, 2023 Section 8(6) Breach Notification:**
   - Upon confirming any **Personal Data Breach** (unauthorized processing, accidental disclosure, loss, or alteration compromising confidentiality, integrity, or availability of PII), the **DPO** and Legal Counsel **shall notify both the Data Protection Board of India (DPBI) and every affected Data Principal** without undue delay in the prescribed statutory format, detailing nature of breach, impact, mitigation taken, and Data Principal protective measures.
3. **Contractual & Vendor Notifications:**
   - Enterprise B2B merchant clients shall be notified per contractual SLAs (typically ≤ 24 hours for confirmed tenant impact).
   - Third-party sub-processors must contractually notify FinNova within **≤ 6 hours** of discovering any incident affecting FinNova systems or data (`RSK-006`) so FinNova can meet its own CERT-In 6-hour clock.

---

## 5. Roles & Responsibilities

| Role | Key Responsibilities |
| :--- | :--- |
| **Incident Commander (CISO)** | Declares P1/P2 incidents, directs CSIRT containment/eradication, signs off on recovery, and submits CERT-In 6-hour notifications. |
| **Data Protection Officer (DPO)** | Assesses PII exposure scope, directs Data Principal impact analysis, and files Section 8(6) DPBI & customer breach notifications. |
| **Lead Cloud / AppSec Responder** | Preserves AWS forensic snapshots/logs, executes IAM/WAF/EKS isolation, patches vulnerabilities, and validates clean restoration. |
| **General Counsel / Legal** | Reviews CERT-In, DPBI, law enforcement, and B2B client disclosures; maintains legal privilege over forensic investigation artifacts. |
| **CEO & Executive Communications** | Authorizes business-critical service shutdowns, approves external customer/press advisories, and chairs P1 executive briefings. |
| **All Personnel & Vendors** | Immediately report suspected phishing, lost laptops, anomalous alerts, or misconfigurations via `#sec-incident` or `security@finnova.in` within 15 minutes; never attempt unauthorized personal forensics. |

---

## 6. Compliance Mapping

| Standard / Statute | Mapped Clauses / Controls | Policy Alignment Summary |
| :--- | :--- | :--- |
| **ISO/IEC 27001:2022** | `A.5.24` (IR planning & preparation), `A.5.25` (Assessment & decision on events), `A.5.26` (Response to incidents), `A.5.27` (Learning from incidents), `A.5.28` (Collection of evidence), `A.6.8` (Event reporting), `A.8.15` (Logging), `A.8.16` (Monitoring) | Covers full 6-phase IR lifecycle, evidence preservation, logging retention, post-incident learning, and tabletop validation. |
| **CERT-In Directions (2022)** | Section 70B(6) IT Act, 2000 — Mandatory **6-hour** incident reporting, **180-day** India log retention, NTP synchronization | Enforces strict P1/P2 escalation clock, pre-staged CERT-In reporting workflows, and synchronized 180-day immutable logs in `ap-south-1`. |
| **India DPDP Act, 2023** | Section 8(6) (Breach intimation to DPBI & Data Principals), Section 8(5) (Safeguards), Schedule (up to ₹200 Cr penalty for non-notification) | Establishes parallel DPO privacy breach assessment and statutory notification workflows to DPBI and affected individuals. |
| **NIST CSF 2.0** | `DE.AE-02` (Event analysis), `RS.MA-01` (Incident response execution), `RS.CO-02` (Internal & external stakeholder reporting), `RS.MI-01` (Containment), `RC.RP-01` (Recovery execution) | Maps operational detection, containment, regulatory reporting, and verified system restoration to CSF 2.0 Detect/Respond/Recover. |

---

## 7. Non-Compliance & Exceptions

- **Zero Exceptions to Statutory Reporting:** No business unit, engineering lead, or executive may delay, suppress, or seek an exception to the **CERT-In 6-hour reporting timeline** or **DPDP Act Section 8(6)** notification obligations.
- **Non-Compliance Consequences:** Deliberate concealment of a security event, unauthorized deletion/alteration of forensic logs, failure to participate in mandatory semi-annual tabletop drills, or unapproved external disclosure during an active incident will result in strict disciplinary action up to termination and statutory/contractual liability.
