#!/usr/bin/env bash
set -euo pipefail
umask 077

source "$HOME/seclab/helpers.sh"

TOKEN_FILE="${ENVELOPE_TOKEN_FILE:-$LAB/private/envelope-token}"

test -s "$TOKEN_FILE"

TOKEN=$(cat "$TOKEN_FILE")

TMP=$(mktemp -d "$LAB/private/envelope.XXXXXX")

cleanup() {
    unset TOKEN DATA_KEY RESPONSE
    rm -rf "$TMP"
}

trap cleanup EXIT

transit() {
    local ENDPOINT="$1"
    local PAYLOAD="$2"

    curl --noproxy '*' -fsS \
        --max-time 20 \
        -H "X-Vault-Token: $TOKEN" \
        -H 'Content-Type: application/json' \
        --data-binary "$PAYLOAD" \
        "$BAO_URL/v1/transit/$ENDPOINT/shop-key"
}

case "${1:-}" in
    encrypt)
        INPUT="${2:?Input file required}"

        test -s "$INPUT"

        NAME=$(basename "$INPUT")
        NAME="${NAME%.*}"

        RESPONSE=$(transit datakey/plaintext \
            '{"bits":256}')

        DATA_KEY=$(jq -er '.data.plaintext' \
            <<< "$RESPONSE")

        jq -er '.data.ciphertext' \
            <<< "$RESPONSE" \
            > "$TMP/wrapped.key"

        unset RESPONSE

        openssl enc -aes-256-cbc \
            -salt -pbkdf2 -iter 100000 \
            -in "$INPUT" \
            -out "$TMP/report.enc" \
            -pass fd:3 \
            3<<< "$DATA_KEY"

        unset DATA_KEY

        mc cp "$TMP/report.enc" \
            "local/finance-reports/$NAME.enc" >&2

        mc cp "$TMP/wrapped.key" \
            "local/finance-reports/$NAME.key" >&2

        echo "PASS: Envelope encryption completed" >&2
        ;;

    decrypt)
        NAME="${2:?Object name required}"

        NAME="${NAME%.enc}"

        mc cp "local/finance-reports/$NAME.enc" \
            "$TMP/report.enc" >&2

        mc cp "local/finance-reports/$NAME.key" \
            "$TMP/wrapped.key" >&2

        PAYLOAD=$(jq -n \
            --rawfile ct "$TMP/wrapped.key" \
            '{ciphertext:($ct|rtrimstr("\n"))}')

        RESPONSE=$(transit decrypt "$PAYLOAD")

        DATA_KEY=$(jq -er '.data.plaintext' \
            <<< "$RESPONSE")

        unset RESPONSE

        openssl enc -d -aes-256-cbc \
            -pbkdf2 -iter 100000 \
            -in "$TMP/report.enc" \
            -out "$TMP/decrypted" \
            -pass fd:3 \
            3<<< "$DATA_KEY"

        unset DATA_KEY

        cat "$TMP/decrypted"
        ;;

    *)
        echo "Usage: $0 encrypt FILE | decrypt OBJECT" >&2
        exit 2
        ;;
esac
