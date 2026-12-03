# Laboratory Reproduction Guide

**Author:** Tariq Hussain

## Environment

- Ubuntu 24.04 LTS
- 2 vCPUs
- Approximately 4 GiB RAM
- Temporary 4 GiB swap used during execution
- Docker Engine
- Trivy 0.69.3
- kubectl 1.30.4
- k3d 5.7.4
- OpenBao 2.1.0

See evidence/tool-versions-final.txt for recorded tool versions.

## Execution sequence

1. Prepare Ubuntu, Docker and required command-line tools.
2. Build the MinIO laboratory image from the pinned source.
3. Generate new local runtime credentials.
4. Scan insecure Terraform and Kubernetes configurations.
5. Apply and scan the remediated configurations.
6. Start MinIO and configure private buckets and IAM policies.
7. Enable finance bucket SSE-S3 encryption.
8. Start OpenBao and enable KV, AppRole, Transit and audit logging.
9. Configure scoped policies and rotate Transit keys.
10. Build insecure and hardened application images.
11. Scan both images and verify the hardened runtime.
12. Create the k3d Kubernetes cluster with secret encryption.
13. Import the hardened application image.
14. Apply namespace, RBAC, deployment and service manifests.
15. Deliver the generated application secret through a mounted file.
16. Apply ingress restrictions and verify allowed and denied traffic.
17. Perform the synthetic incident response exercise.
18. Revoke compromised identities and rotate the database credential.
19. Execute the automated security gate and negative tests.
20. Perform envelope encryption and key rewrapping.
21. Apply default-deny egress and explicit exceptions.
22. Execute the original and compatibility-aware validators.
23. Consolidate evidence and generate the portfolio.
24. Review publication evidence and exclude private runtime data.

## Offline reproduction

The published repository includes the source configurations,
recorded evidence, report generator and graphics generator.

From the repository root:

    python3 tools/build-security-report.py
    python3 tools/generate-portfolio.py

## Live reproduction requirements

The live environment must be recreated with newly generated
credentials, appropriate Docker images, a running OpenBao
instance, MinIO buckets and policies, and a Kubernetes cluster.

The helper and validator scripts use the original ~/seclab
workspace convention.

Private runtime files are deliberately not published.

The execution sequence above is an implementation overview,
not a fully automated bootstrap installer.

## Cleanup principles

Verify repository integrity and preserve required evidence
before removing temporary containers, Kubernetes resources,
runtime credentials, storage data, temporary swap and caches.

Do not remove the underlying Ubuntu installation or unrelated
resources.

## Assurance

The original validator remains unchanged. The separate
compatibility-aware validator addresses the MinIO terminology
difference through policy inspection and HTTP verification.
