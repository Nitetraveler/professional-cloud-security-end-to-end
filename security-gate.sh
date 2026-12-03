#!/usr/bin/env bash
set -uo pipefail

source "$HOME/seclab/helpers.sh" || exit 1

cd "$LAB" || exit 1

IAC_DIR="${IAC_DIR:-$LAB/iac/fixed}"
K8S_DIR="${K8S_DIR:-$LAB/k8s/app}"
APP_DIR="${APP_DIR:-$LAB/app}"
IMAGE="${IMAGE:-shop-api:1.0}"

S3_URL="${S3_URL:-http://127.0.0.1:9000/finance-reports/q1-report.csv}"

PASSES=0
FAILS=0

pass() {
    printf '[PASS] %s\n' "$1"
    PASSES=$((PASSES+1))
}

fail() {
    printf '[FAIL] %s\n' "$1"
    FAILS=$((FAILS+1))
}

check() {
    local DESCRIPTION="$1"
    shift

    if "$@" >/dev/null 2>&1
    then
        pass "$DESCRIPTION"
    else
        fail "$DESCRIPTION"
    fi
}

scan_config() {
    local DIR="$1"

    test -d "$DIR" || return 1
    test -n "$(find "$DIR" -type f -print -quit)" || return 1

    trivy config -q \
        --severity HIGH,CRITICAL \
        --exit-code 1 \
        "$DIR"
}

scan_image() {
    docker image inspect "$IMAGE" >/dev/null 2>&1 || return 1

    trivy image -q \
        --severity HIGH,CRITICAL \
        --ignore-unfixed \
        --exit-code 1 \
        "$IMAGE"
}

anonymous_blocked() {
    local CODE

    CODE=$(curl --noproxy '*' -sS \
        --connect-timeout 5 \
        --max-time 10 \
        -o /dev/null \
        -w '%{http_code}' \
        "$S3_URL") || return 1

    test "$CODE" = 403
}

restricted_namespace() {
    local LEVEL

    LEVEL=$(kubectl get namespace shop \
        -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}') \
        || return 1

    test "$LEVEL" = restricted
}

default_deny_present() {
    kubectl -n shop get networkpolicy \
        default-deny-ingress -o json \
        | jq -e '
            .spec.podSelector == {} and
            (.spec.policyTypes | index("Ingress") != null) and
            ((.spec.ingress // []) | length == 0)
        '
}

no_secret_env() {
    local CONFIG

    CONFIG=$(docker image inspect "$IMAGE") || return 1

    printf '%s\n' "$CONFIG" \
        | jq -e '
            .[0].Config.Env // [] |
            all(
                test(
                    "^[^=]*(PASSWORD|SECRET|TOKEN|API_KEY|ACCESS_KEY)[^=]*=";
                    "i"
                ) | not
            )
        '
}

echo "=============================================="
echo " CLOUD-NATIVE AUTOMATED SECURITY GATE"
echo " Author: Tariq Hussain"
echo "=============================================="

echo "Image: $IMAGE"
echo "IaC directory: $IAC_DIR"
echo "Kubernetes directory: $K8S_DIR"
echo "Application directory: $APP_DIR"
echo

check "IaC has no HIGH/CRITICAL misconfigurations" \
    scan_config "$IAC_DIR"

check "Kubernetes manifests have no HIGH/CRITICAL misconfigurations" \
    scan_config "$K8S_DIR"

check "Dockerfile has no HIGH/CRITICAL misconfigurations" \
    scan_config "$APP_DIR"

check "Image has no fixable HIGH/CRITICAL vulnerabilities" \
    scan_image

check "Object storage blocks anonymous reads" \
    anonymous_blocked

check "Namespace enforces restricted PSS" \
    restricted_namespace

check "NetworkPolicy default-deny-ingress present" \
    default_deny_present

check "Image has no secrets in ENV" \
    no_secret_env

echo
echo "----------------------------------------------"
echo "Passed: $PASSES"
echo "Failed: $FAILS"

if test "$FAILS" -eq 0
then
    echo "GATE RESULT: PASSED"
    exit 0
else
    echo "GATE RESULT: FAILED ($FAILS check(s))"
    exit 1
fi
