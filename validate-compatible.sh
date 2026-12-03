#!/usr/bin/env bash
set -uo pipefail
source "$HOME/seclab/helpers.sh"
cd "$LAB" || exit 1
P=0; F=0
ok() { echo "[PASS] $1"; P=$((P+1)); }
ko() { echo "[FAIL] $1"; F=$((F+1)); }
t()  { local d="$1"; shift; if "$@" >/dev/null 2>&1; then ok "$d"; else ko "$d"; fi; }
API=http://shop-api.shop.svc.cluster.local:8080/health

# Task 1
t "T1 insecure IaC is detected"            bash -c "! trivy config -q --severity HIGH,CRITICAL --exit-code 1 $LAB/iac/insecure"
t "T1 fixed IaC clean"                     trivy config -q --severity HIGH,CRITICAL --exit-code 1 "$LAB/iac/fixed"
t "T1 fixed K8s manifests clean"           trivy config -q --severity HIGH,CRITICAL --exit-code 1 "$LAB/k8s/app"

# Task 2
t "T2 SSE-S3 on finance-reports"           bash -c "mc encrypt info local/finance-reports | grep -qi sse-s3"
t "T2 no plaintext on disk"                bash -c "! sudo grep -rq CONFIDENTIAL-Q1-REVENUE $LAB/minio-data/finance-reports"
t "T2 anonymous read blocked"              bash -c '[ "$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:9000/finance-reports/q1-report.csv)" = 403 ]'
t "T2 app-logs not public" bash -o pipefail -c '
    mc --json anonymous get local/app-logs |
        jq -e ".status==\"success\" and (.permission==\"private\" or .permission==\"none\")" >/dev/null &&
    CODE=$(curl --noproxy "*" -sS --max-time 10 -o /dev/null -w "%{http_code}" http://127.0.0.1:9000/app-logs/app.log) &&
    test "$CODE" = 403
' 
t "T2 analyst policy attached"             bash -c "mc admin user info local analyst | grep -q finance-readonly"
t "T2 app-writer policy attached"          bash -c "mc admin user info local app-writer | grep -q app-writer"

# Task 3
t "T3 audit device enabled"                bash -c "bao audit list -format=json | jq -e 'has(\"file/\")'"
t "T3 shop-app policy scoped"              bash -c "bao policy read shop-app | grep -q 'secret/data/shop/' && ! bao policy read shop-app | grep -q finance"
t "T3 transit rotated + v1 retired"        bash -c "bao read -format=json transit/keys/shop-key | jq -e '.data.latest_version>=2 and .data.min_decryption_version>=2'"

# Task 4
t "T4 image runs as 10001"                 bash -c '[ "$(docker inspect -f "{{.Config.User}}" shop-api:1.0)" = "10001:10001" ]'
t "T4 image passes vuln gate"              trivy image -q --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 shop-api:1.0

# Task 5
t "T5 namespace enforces restricted"       bash -c '[ "$(kubectl get ns shop -o jsonpath="{.metadata.labels.pod-security\.kubernetes\.io/enforce}")" = restricted ]'
t "T5 shop-api available"                  kubectl -n shop rollout status deploy/shop-api --timeout=60s
t "T5 deployer can patch deployments"      kubectl auth can-i patch deployments -n shop --as=system:serviceaccount:shop:shop-deployer
t "T5 deployer cannot read secrets"        bash -c "! kubectl auth can-i get secrets -n shop --as=system:serviceaccount:shop:shop-deployer"

# Task 6
t "T6 secrets encryption enabled"          bash -c "docker exec k3d-seclab-server-0 k3s secrets-encrypt status | grep -q 'Encryption Status: Enabled'"
t "T6 frontend reaches api"                kubectl -n shop exec frontend -- wget -qO- -T 3 "$API"
t "T6 intruder blocked"                    bash -c "! kubectl -n shop exec intruder -- wget -qO- -T 3 $API"

# Task 7
t "T7 leaked secret_id unusable"           bash -c "curl -s -X POST -d '{\"role_id\":\"'\$(cat $LAB/bao/role_id)'\",\"secret_id\":\"'\$(cat $LAB/ir/leaked_secret_id)'\"}' $BAO_URL/v1/auth/approle/login | jq -e '.errors'"
t "T7 DB credential rotated"               bash -c "bao kv metadata get -format=json secret/shop/db | jq -e '.data.current_version>=2'"
t "T7 k8s secret matches rotated value"    bash -c '[ "$(kubectl -n shop get secret shop-db -o jsonpath="{.data.password}" | base64 -d)" = "$(bao kv get -field=password secret/shop/db)" ]'
t "T7 analyst disabled"                    bash -c "mc admin user info local analyst | grep -qi disabled"
t "T7 incident report complete"            bash -c "test -s $LAB/ir/incident-report.md && ! grep -q TODO $LAB/ir/incident-report.md"

# Task 8
t "T8 gate passes good build"              "$LAB/security-gate.sh"
t "T8 gate fails bad image"                bash -c "! IMAGE=shop-api:insecure $LAB/security-gate.sh"

echo "--------------------------------"
echo "Passed: $P   Failed: $F"
[ "$F" -eq 0 ]
