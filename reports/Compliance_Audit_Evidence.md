# FinNova Automated GRC & Cloud Compliance Evidence Report

- **Risk Register Validated:** 15 risks (`RSK-001`–`RSK-015`)
- **ISO 27001:2022 SoA Validated:** 25 Annex A controls
- **Corporate Policies Audited:** 3 compliant with DPDP & CERT-In 6h clauses
- **IAM Policy Findings:** 3
- **AWS Baseline IaC Findings:** 4

## AWS IAM & Infrastructure Audit Findings

| Severity | Rule ID | Resource / Policy | Control Mapping / Detail |
| :--- | :--- | :--- | :--- |
| **CRITICAL** | `FN-IAM-001` | `FinNova-Legacy-CI-Admin-Unsafe/LegacyFullAdmin` | Wildcard administrative Action ('*' or 'service:*') violates least privilege (ISO A.8.2). |
| **HIGH** | `FN-IAM-002` | `FinNova-Legacy-CI-Admin-Unsafe/LegacyFullAdmin` | Wildcard Resource '*' permits unrestricted blast radius across AWS accounts/buckets. |
| **HIGH** | `FN-IAM-003` | `FinNova-Legacy-CI-Admin-Unsafe/LegacyFullAdmin` | Sensitive Allow statement lacks explicit aws:MultiFactorAuthPresent condition (ISO A.8.5). |
| **CRITICAL** | `FN-IAC-S3-PUBLIC` | `s3://finnova-kyc-legacy-export` | RSK-001 | ISO A.8.9 | DPDP Sec 8(5) — S3 bucket lacks BlockPublicAcls / BlockPublicPolicy protection. |
| **HIGH** | `FN-IAC-RDS-ENCRYPT` | `rds:finnova-ledger-staging` | ISO A.8.24 | DPDP Sec 8(5) — RDS database storage encryption at rest is disabled. |
| **CRITICAL** | `FN-IAC-SG-OPEN` | `sg:sg-legacy-bastion:22` | ISO A.8.20 | CIS AWS 5.2 — Management/DB port 22 exposed to 0.0.0.0/0. |
| **HIGH** | `FN-IAC-CLOUDTRAIL-RETENTION` | `cloudtrail:global` | RSK-005 | ISO A.8.15 | CERT-In 2022 (180-day logs) — CloudTrail must be multi-region with >= 180 days rolling retention in India. |
