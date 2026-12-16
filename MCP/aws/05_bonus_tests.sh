#!/usr/bin/env bash
# Bonus step 4 - tests of the DEPLOYED MCP server from outside, over HTTPS (no -k: the certificate must be valid).
#   - request without token  -> 401        - request with a wrong token -> 401
#   - manager: tools are listed, search works, writing is refused (role check)
#   - staff: add 1 then remove 1 (stock ends where it started), a huge removal is refused
# Output: evidence/bonus_deployed_tests.txt        Run:  cd ~/MCP/aws && bash 05_bonus_tests.sh
# Self-test against the local stack (no AWS):  LOCAL_MCP_URL=http://localhost:8001/mcp bash 05_bonus_tests.sh
set -uo pipefail
BONUS_AWS="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-$(command -v python3 || command -v python)}"

if [ -n "${LOCAL_MCP_URL:-}" ]; then
  URL="$LOCAL_MCP_URL"; HEALTH_URL="${LOCAL_APP_URL:-http://localhost:8080}/health"; EVID="${EVID:-${TMPDIR:-/tmp}}"
  tok() { grep '^API_TOKENS=' "$BONUS_AWS/../.env" | cut -d= -f2 | tr ',' '\n' | grep "^$1:" | cut -d: -f2 | tr -d '\r'; }
  STAFF=$(tok staff1); MANAGER=$(tok manager1)
else
  source "$BONUS_AWS/lib.sh"
  DOMAIN=$("${SSH[@]}" "grep '^MCP_DOMAIN=' ~/inventory/.env | cut -d= -f2")
  URL="https://$DOMAIN/mcp"; HEALTH_URL="https://$DOMAIN/health"
  STAFF=$(grep '^staff1:' "$BONUS_AWS/mcp_tokens.txt" | cut -d: -f2)
  MANAGER=$(grep '^manager1:' "$BONUS_AWS/mcp_tokens.txt" | cut -d: -f2)
fi

CK=(); [ -n "${LOCAL_INSECURE:-}" ] && CK=(-k)     # -k only for the local self-signed test, never on AWS
PASS=0; FAIL=0
check() { if [ "$2" = "1" ]; then PASS=$((PASS+1)); echo "[PASS] $1 ${3:-}"; else FAIL=$((FAIL+1)); echo "[FAIL] $1 ${3:-}"; fi; }
H=(-H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream')
status() { curl -s "${CK[@]}" -o /dev/null -w '%{http_code}' -X POST "$URL" "${H[@]}" "${@:2}" -d "$1"; }
call() { curl -s "${CK[@]}" -X POST "$URL" "${H[@]}" -H "Authorization: Bearer $1" -d "{\"jsonrpc\":\"2.0\",\"id\":2,\"method\":\"tools/call\",\"params\":{\"name\":\"$2\",\"arguments\":$3}}"; }
J() { "$PY" -c "import sys,json; d=json.load(sys.stdin); $1"; }
LIST='{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

{
echo "== date $(date -u +%FT%TZ)   endpoint $URL"
check "web app health (through HTTPS when deployed)" "$([ "$(curl -s "${CK[@]}" -o /dev/null -w '%{http_code}' "$HEALTH_URL")" = 200 ] && echo 1 || echo 0)"
s=$(status "$LIST"); check "MCP: request without token is rejected" "$([ "$s" = 401 ] && echo 1 || echo 0)" "HTTP $s"
s=$(status "$LIST" -H "Authorization: Bearer wrong-token"); check "MCP: wrong token is rejected" "$([ "$s" = 401 ] && echo 1 || echo 0)" "HTTP $s"
names=$(curl -s "${CK[@]}" -X POST "$URL" "${H[@]}" -H "Authorization: Bearer $MANAGER" -d "$LIST" | J "print(' '.join(sorted(t['name'] for t in d['result']['tools'])))")
check "MCP: 4 tools are listed for the manager token" "$([ "$names" = "check_stock list_low_stock search_items update_quantity" ] && echo 1 || echo 0)" "$names"
found=$(call "$MANAGER" search_items '{"query":"HDMI"}' | J "print(json.loads(d['result']['content'][0]['text'])['items'][0]['id'])")
check "manager: search_items finds an item" "$([ -n "$found" ] && echo 1 || echo 0)" "item id $found"
before=$(call "$MANAGER" check_stock "{\"item_id\":$found}" | J "print(json.loads(d['result']['content'][0]['text'])['quantity'])")
r=$(call "$MANAGER" update_quantity "{\"item_id\":$found,\"delta\":1}" | J "print(d['result']['isError'], d['result']['content'][0]['text'])")
check "manager: writing is refused (role check)" "$(echo "$r" | grep -q '^True.*403' && echo 1 || echo 0)" "$r"
after_add=$(call "$STAFF" update_quantity "{\"item_id\":$found,\"delta\":1}" | J "print(json.loads(d['result']['content'][0]['text'])['quantity'])")
num() { [[ "$1" =~ ^[0-9]+$ ]]; }    # empty or non-numeric values must never count as a pass
check "staff: adding 1 works" "$(num "$before" && num "$after_add" && [ "$after_add" = "$((before+1))" ] && echo 1 || echo 0)" "$before -> $after_add"
after_rm=$(call "$STAFF" update_quantity "{\"item_id\":$found,\"delta\":-1}" | J "print(json.loads(d['result']['content'][0]['text'])['quantity'])")
check "staff: removing 1 restores the quantity" "$(num "$before" && num "$after_rm" && [ "$after_rm" = "$before" ] && echo 1 || echo 0)" "$after_add -> $after_rm"
r=$(call "$STAFF" update_quantity "{\"item_id\":$found,\"delta\":-1000000}" | J "print(d['result']['isError'], d['result']['content'][0]['text'])")
check "input validation: a huge removal is refused" "$(echo "$r" | grep -q '^True' && echo 1 || echo 0)" "$r"
echo; echo "$PASS passed, $FAIL failed"
} 2>&1 | tee "$EVID/bonus_deployed_tests.txt"
