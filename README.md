# Professional Cloud Security I

## Securing a Cloud-Native Workload End to End

**Author:** Tariq Hussain  
**Completion date:** 3 December 2026  
**Environment:** Ubuntu 24.04 LTS  
**Project type:** Hands-on cloud security engineering laboratory

![Executive dashboard](portfolio/summary/25-executive-dashboard.png)

## Executive summary

This project demonstrates end-to-end security engineering
for a simulated cloud-native application using infrastructure
security scanning, encrypted object storage, secrets management,
container hardening, Kubernetes security, incident response
and automated security validation.

All eight main tasks and both advanced challenges were completed.

## Measured outcomes

| Metric | Result |
|---|---:|
| Main tasks completed | 8/8 |
| Advanced challenges completed | 2/2 |
| Original validator | 27/28 |
| Compatibility-aware validator | 28/28 |
| Secure deployment gate | 8/8 |
| HIGH/CRITICAL scanner findings before | 223 |
| HIGH/CRITICAL scanner findings after | 0 |
| Container image size before | 214.18 MB |
| Container image size after | 125.90 MB |
| Image size reduction | 41.22% |
| Incident recovery interval | 212.66 seconds |
| Unauthorized requests detected | 5 |
| Kubernetes network policies | 5 |
| Healthy workloads | 3/3 |
| Final workload restarts | 0 |
| Professional portfolio graphics | 30 |

Scanner findings are not necessarily unique vulnerabilities.

## Architecture

![Architecture](portfolio/architecture/01-end-to-end-architecture.png)

The laboratory uses:

- Ubuntu Linux and Docker Engine
- Terraform configuration files
- Trivy security scanning
- MinIO object storage
- OpenBao KV v2, AppRole and Transit
- Python Flask and Gunicorn
- Kubernetes through k3d and K3s
- Kubernetes RBAC and Pod Security Admission
- Kubernetes NetworkPolicy
- OpenSSL envelope encryption
- Matplotlib and Graphviz
- Git and GitHub

## Main tasks

### Task 1: Infrastructure-as-Code security

Detected and remediated insecure Terraform and Kubernetes
configurations, including excessive IAM privileges, public
storage exposure and insecure workload settings.

Terraform findings decreased from eight to zero.
Kubernetes findings decreased from five to zero.

### Task 2: Object storage security

Implemented private storage buckets, SSE-S3 encryption,
least-privilege identities and anonymous-access restrictions.

Verified encrypted storage and HTTP 403 responses for
anonymous object requests.

### Task 3: Secrets and cryptographic services

Implemented scoped OpenBao policies, AppRole authentication,
KV v2 secrets, audit logging and Transit key rotation.

Verified authorized operations and rejected unauthorized
access to finance secrets.

### Task 4: Container security

Replaced the insecure application image with a hardened
non-root runtime using UID and GID 10001.

Removed unnecessary runtime package-installation tooling,
applied read-only filesystem restrictions and dropped
Linux capabilities.

HIGH/CRITICAL image findings decreased from 208 to zero.

![Container optimization](portfolio/analytics/12-image-size.png)

### Task 5: Kubernetes workload security

Implemented restricted Pod Security Admission, dedicated
service accounts, scoped RBAC, mounted secrets and hardened
application security contexts.

Verified rejection of privileged workloads and direct
unauthorized Kubernetes API operations.

### Task 6: Encryption and network isolation

Enabled K3s secret encryption and implemented default-deny
ingress with an explicit frontend-to-API exception.

Verified authorized frontend connectivity and denied
intruder connectivity.

### Task 7: Incident response

Simulated misuse of a leaked AppRole Secret ID, identified
five denied requests in audit evidence, revoked compromised
access, disabled the analyst identity and rotated the
application database credential.

Verified application recovery after 212.66 seconds,
measured from the first recorded denial.

See [incident report](ir/incident-report.md).

### Task 8: Automated security gate

Implemented eight automated security checks and tested
five positive and negative scenarios.

| Scenario | Passed | Failed |
|---|---:|---:|
| Secure deployment | 8 | 0 |
| Insecure configuration and image | 4 | 4 |
| Insecure image only | 6 | 2 |
| Storage regression | 7 | 1 |
| Restored deployment | 8 | 0 |

Negative-test failures represent successful detection
of deliberately insecure configurations.

## Advanced challenges

### Challenge 1: Envelope encryption

Implemented client-side encryption with OpenBao-wrapped
data keys, encrypted object storage, Transit key rotation
and data-key rewrapping.

Verified that the encrypted report remained unchanged
after key rotation and that revoked decryption access
was denied.

![Envelope encryption](portfolio/architecture/08-envelope-encryption.png)

### Challenge 2: Kubernetes egress isolation

Implemented default-deny egress, DNS exceptions and
explicit frontend-to-API connectivity.

External HTTP connectivity returned HTTP 200 before
hardening and was blocked after hardening.

DNS and authorized internal API connectivity remained
functional.

![Egress isolation](portfolio/security/22-egress-isolation.png)

## Security findings

![Security findings](portfolio/analytics/09-findings-before-after.png)

| Scan category | Before | After |
|---|---:|---:|
| Terraform | 8 | 0 |
| Kubernetes | 5 | 0 |
| Dockerfile | 2 | 0 |
| Container image | 208 | 0 |
| Total | 223 | 0 |

These results reflect the recorded scanner versions,
database state, selected severity levels and scan scope.

## Validation transparency

The original validator is preserved unchanged.

It returned 27 passed checks and one failed check because
the installed MinIO client reports private bucket access
using "private", while the original validator expects "none".

Independent verification confirmed that the bucket was
private and anonymous object access returned HTTP 403.

The separately documented compatibility-aware validator
checks the machine-readable policy and actual anonymous
access denial. It returned 28 passed checks and zero failures.

See [validator compatibility assessment](docs/validator-compatibility.md).

![Validation results](portfolio/summary/27-validator-compatibility.png)

## Repository structure

| Directory | Purpose |
|---|---|
| app/ | Hardened application |
| app-insecure/ | Deliberately insecure baseline |
| iac/ | Terraform baseline and remediated configurations |
| k8s/ | Kubernetes workloads, RBAC and network policies |
| minio/ | Object storage IAM policies and build materials |
| bao/ | Secrets and Transit policy materials |
| ir/ | Sanitized incident response evidence |
| challenge/ | Advanced challenge implementation |
| evidence/ | Recorded execution and validation evidence |
| reports/ | Machine-readable consolidated results |
| tools/ | Report and portfolio generation scripts |
| docs/ | Technical documentation |
| portfolio/ | Thirty professional graphics |

## Reproduce the offline reports

Clone this repository and install the visualization dependencies:

    sudo apt-get update
    sudo apt-get install -y python3 python3-matplotlib python3-pil

From the repository root:

    python3 tools/build-security-report.py
    python3 tools/generate-portfolio.py

These operations use the recorded evidence and do not require
live infrastructure or private credentials.

Live validation requires recreating the laboratory services,
runtime credentials, images and Kubernetes cluster.

## Validation commands

On the configured live laboratory instance:

    cd ~/seclab
    source helpers.sh
    ./validate.sh
    ./validate-compatible.sh
    ./security-gate.sh

The original validator's expected compatibility discrepancy
is documented rather than concealed.

## Evidence and portfolio

- [Consolidated security report](reports/security-summary.json)
- [Original validator results](evidence/original-validator-results.txt)
- [Compatible validator results](evidence/compatible-validator-results.txt)
- [Publication redaction manifest](reports/publication-redactions.json)
- [Incident response report](ir/incident-report.md)
- [Complete portfolio gallery](portfolio/README.md)

## Security and assurance limitations

This is an isolated educational laboratory, not a production
security certification or penetration test.

- Terraform was evaluated through static analysis.
- OpenBao was operated in development mode.
- All business data and credentials were synthetic.
- Database secret delivery was tested without a real database.
- Envelope access revocation is not irreversible key destruction.
- AES-CBC envelope encryption does not provide authenticated
  encryption; production implementations should use AEAD.
- Direct RBAC denial does not eliminate indirect access through
  permitted workload modification.
- Environment variable secret detection is heuristic.
- Scanner results are point-in-time and scope-dependent.
- Runtime file removal does not guarantee that files are absent
  from all underlying container image layers.
- Publication evidence contains documented privacy redactions.

Private credentials, raw audit logs, kubeconfig files,
runtime storage data and authentication material are excluded.

## Author

**Tariq Hussain**

Cloud Security | DevSecOps | Kubernetes | AIOps

![Project completion](portfolio/summary/30-project-completion.png)
