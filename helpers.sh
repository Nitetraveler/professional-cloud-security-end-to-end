#!/usr/bin/env bash

export LAB="$HOME/seclab"
export PATH="$LAB/bin:$PATH"
export BAO_URL="http://127.0.0.1:8200"
export KUBECONFIG="$LAB/private/kubeconfig"
export MC_CONFIG_DIR="$LAB/private/mc"

source "$LAB/.env"

bao() {
    docker exec -i \
        -e BAO_ADDR=http://127.0.0.1:8200 \
        -e BAO_TOKEN="${BAO_ROOT_TOKEN:-root}" \
        openbao bao "$@"
}

export -f bao
