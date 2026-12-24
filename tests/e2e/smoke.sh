#!/usr/bin/env bash
# End-to-end smoke test against a running deployment.
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"

echo "healthcheck"
curl -fsS "${BASE_URL}/health" | jq -e '.status == "UP"'

echo "Testing accounts create"
curl -fsS -X POST "${BASE_URL}/accounts" -H 'content-type: application/json' \
  -d '{"id":"e2e-alice","balance":"100"}' >/dev/null
curl -fsS -X POST "${BASE_URL}/accounts" -H 'content-type: application/json' \
  -d '{"id":"e2e-bob","balance":"0"}' >/dev/null

echo "Testing transfer"
curl -fsS -X POST "${BASE_URL}/transfers" -H 'content-type: application/json' \
  -d '{"source":"e2e-alice","destination":"e2e-bob","amount":"25"}' | jq -e '.id'

echo "Testing balances"
curl -fsS "${BASE_URL}/accounts/e2e-alice" | jq -e '.balance == "75"'
curl -fsS "${BASE_URL}/accounts/e2e-bob" | jq -e '.balance == "25"'

echo "Testing metrics"
curl -fsS "${BASE_URL}/metrics" | grep -q 'ledger_transfers_total'

echo "smoke OK"
