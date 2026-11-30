# FinNova Cloud Pvt. Ltd. — Access Control Policy

## 1. Document Control

| Attribute | Details |
| :--- | :--- |
| **Document ID** | `FN-POL-002` |
| **Policy Title** | Identity, Authentication & Access Control Policy |
| **Version** | `1.0` |
| **Owner** | Head of Information Security (CISO) & Head of Platform Engineering |
| **Approval Authority** | Chief Executive Officer (CEO) & CISO |
| **Approval Date** | `2026-11-30` |
| **Effective Date** | `2026-11-30` |
| **Review Cycle** | Annual (with Quarterly Access Review verification) |
| **Classification** | Internal / Audit-Ready |

---

## 2. Purpose

This policy defines mandatory controls for identity lifecycle management, Role-Based Access Control (RBAC), Least Privilege, Multi-Factor Authentication (MFA), AWS IAM governance, and periodic access recertification. It directly mitigates critical unauthorized-access and privilege-escalation risks (`RSK-002`, `RSK-007`, `RSK-012`) across FinNova’s financial ledger databases, cloud infrastructure, and customer PII repositories.

---

## 3. Scope

This policy governs all human identities (employees, executives, contractors, third-party support personnel) and non-human identities (CI/CD service accounts, API tokens, IAM roles, workloads) accessing:
- AWS Cloud Control Plane, AWS Organizations accounts, S3 buckets, EKS clusters, and RDS PostgreSQL instances.
- Identity Provider (Okta), Google Workspace, GitHub Enterprise, Datadog SIEM, and internal Merchant Support Admin Portals.
- FinNova Bengaluru corporate office physical access zones (RFID badge access).

---

## 4. Policy Statements

### 4.1 Role-Based Access Control (RBAC) & Least Privilege
1. Access to all systems, repositories, and financial databases shall be granted strictly on a **Need-to-Know** and **Least Privilege** basis using predefined RBAC groups mapped to job functions.
2. **Separation of Duties (SoD):** Engineering personnel who author application code may not independently approve and deploy changes to production without peer review (`A.8.32`), nor alter production financial settlement records directly.
3. Shared generic user accounts (e.g., `admin@`, `devops@`) are strictly prohibited across all cloud, database, and SaaS platforms.

### 4.2 Multi-Factor Authentication (MFA) & Device Trust
1. Phishing-resistant MFA (**FIDO2/WebAuthn hardware keys** or enforced Okta Verify/TOTP) is **mandatory for 100% of human access** across Okta SSO, Google Workspace, GitHub Enterprise, VPN, and all AWS consoles.
2. SMS-based or voice-call OTPs are **prohibited** for administrative or cloud console authentication.
3. Authentication to sensitive cloud or repository tiers requires **Okta Device Trust** validation confirming active MDM enrollment, Full-Disk Encryption, OS patch currency, and healthy CrowdStrike EDR status (`A.8.1`).

### 4.3 AWS IAM Governance & Privileged Access Management
1. **AWS Root User Governance:** Root accounts across all AWS Organizations accounts must have hardware FIDO2 MFA locked in a dual-custody physical safe, zero root access keys, and CloudTrail real-time alerting on any root login attempt.
2. **Federation Over Static IAM Users:** Individual IAM console users and long-lived static AWS access keys (`AKIA...`) are prohibited (`RSK-002`). All human access must federate through **AWS IAM Identity Center (Okta SSO)** using short-lived STS tokens (maximum session duration: **4 hours** for privileged roles, **8 hours** for read-only roles).
3. **Workload & CI/CD Identities:** GitHub Actions, EKS pods, and Lambda functions must authenticate exclusively via **OIDC Federation / IAM Roles for Service Accounts (IRSA)** with least-privilege scoped policies.
4. **Zero Standing Production Privilege (Just-in-Time Access):** No engineer shall retain permanent `AdministratorAccess`, `db_admin`, or EKS `cluster-admin` privileges in production (`RSK-007`). Elevated access requires a Jira/Slack JIT request with peer/manager approval, maximum **4-hour time-bound elevation**, and immutable session logging.

### 4.4 Joiner-Mover-Leaver (JML) & Quarterly Access Reviews
1. **Joiners:** Access is provisioned automatically via HRIS-to-Okta role mapping following confirmed Background Verification (`A.6.1`) and manager approval.
2. **Movers:** Role or department transfers trigger immediate automated revocation of prior RBAC entitlements within **24 hours**.
3. **Leavers:** Voluntary or involuntary terminations trigger automated HRIS-to-Okta deprovisioning revoking SSO, AWS sessions, GitHub, VPN, and physical RFID badges within **≤ 1 hour** of separation notice.
4. **Quarterly Access Reviews:** System owners and the CISO shall conduct formal **Quarterly Access Certifications** across AWS IAM Identity Center, Production RDS PostgreSQL, GitHub Enterprise, and Merchant Admin Portals. Uncertified or stale accounts (inactive > 30 days) shall be revoked within **48 hours** (`A.5.18`).

---

## 5. Roles & Responsibilities

| Role | Key Responsibilities |
| :--- | :--- |
| **Head of InfoSec (CISO)** | Owns this policy, reviews quarterly access certification completion, audits IAM credential reports, and approves privileged access models. |
| **Head of Platform Engineering** | Implements AWS Organizations SCPs, IAM Identity Center federation, OIDC workload roles, and JIT ephemeral access workflows. |
| **IT Operations Lead** | Administers Okta SSO, MDM/Device Trust posture policies, HRIS-to-Okta JML automation, and physical RFID badge reconciliations. |
| **System / Engineering Managers** | Approve initial RBAC access requests and complete quarterly access recertifications for their direct reports and service accounts. |
| **People / HR Team** | Triggers timely HRIS onboarding and immediate termination events ensuring ≤ 1-hour access revocation compliance. |

---

## 6. Compliance Mapping

| Standard / Statute | Mapped Clauses / Controls | Policy Alignment Summary |
| :--- | :--- | :--- |
| **ISO/IEC 27001:2022** | `A.5.15` (Access control), `A.5.18` (Access rights), `A.6.5` (Termination responsibilities), `A.7.2` (Physical entry), `A.8.1` (Endpoints), `A.8.2` (Privileged access rights), `A.8.5` (Secure authentication) | Enforces RBAC, quarterly access reviews, <1h leaver revocation, JIT privileged elevation, Device Trust, and mandatory MFA. |
| **India DPDP Act, 2023** | Section 8(5) (Reasonable Security Safeguards to prevent personal data breach) | Restricts access to customer PII and KYC repositories via least privilege, JIT DB elevation, and phishing-resistant MFA—mitigating breach exposure under the ₹250 Cr penalty tier. |
| **NIST CSF 2.0** | `PR.AA-01` (Identity & credential management), `PR.AA-03` (Authentication), `PR.AA-05` (Access permissions & least privilege), `PR.AA-06` (Physical access) | Aligns identity governance, zero static secrets, federated SSO, and access recertification to CSF 2.0 Protect outcomes. |

---

## 7. Non-Compliance & Exceptions

- **Exceptions:** Temporary legacy service accounts or vendor integrations unable to support OIDC or SSO/MFA require a formal Risk Exception approved by the CISO with compensating network/IP allowlisting, read-only scoping, and a hard **60-day migration deadline**.
- **Enforcement:** Automated AWS Config / IAM Access Analyzer rules will auto-quarantine unapproved static IAM access keys or non-MFA console users. Deliberate bypassing of access controls, credential sharing, or failure by managers to complete quarterly access reviews within 10 business days will trigger escalation to the CEO and potential revocation of administrative privileges or disciplinary action.
