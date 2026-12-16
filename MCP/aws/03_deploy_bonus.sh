#!/usr/bin/env bash
# Bonus step 3 - deploy the MCP server, the agent and the HTTPS proxy on the EC2 instance.
# Needs: the core stack already deployed (aws/05_deploy_app.sh), 01_open_443.sh and 02_set_secrets.sh done,
# and this whole MCP folder uploaded to CloudShell (as ~/MCP).
# Run in CloudShell:  cd ~/MCP/aws && bash 03_deploy_bonus.sh
# Safe to repeat. Run it again after an instance restart (it refreshes the DuckDNS address first).
set -euo pipefail
BONUS_AWS="$(cd "$(dirname "$0")" && pwd)"
source "$BONUS_AWS/lib.sh"     # sets IP, KEY, SSH and moves to MCP/aws

DOMAIN=$("${SSH[@]}" "grep '^MCP_DOMAIN=' ~/inventory/.env | cut -d= -f2")
[ -n "$DOMAIN" ] || { echo "run 02_set_secrets.sh first"; exit 1; }

echo "== 1. point $DOMAIN at the server"
bash "$BONUS_AWS/04_update_duckdns.sh"

echo "== 2. copy the project (without secrets, tests and evidence)"
tar czf /tmp/bonus_app.tgz -C .. --exclude=./aws --exclude=./.env --exclude=./evidence --exclude=./tests \
    --exclude=./README.md --exclude=./make_diagram.py .
scp -i "$KEY" -o StrictHostKeyChecking=accept-new /tmp/bonus_app.tgz "ec2-user@$IP:/tmp/bonus_app.tgz"

echo "== 3. build and start (core + bonus + HTTPS edge)"
"${SSH[@]}" "DOMAIN=$DOMAIN bash -s" <<'REMOTE'
set -euo pipefail
cd ~/inventory
tar xzf /tmp/bonus_app.tgz
MYIP=$(curl -s https://checkip.amazonaws.com)
echo "waiting until $DOMAIN points to $MYIP ..."
for i in $(seq 1 30); do [ "$(getent hosts "$DOMAIN" | awk '{print $1}' | head -1)" = "$MYIP" ] && break; sleep 5; done
C="sudo docker compose -f compose.yaml -f compose.bonus.yaml --profile edge"
$C up -d --build
sleep 25
$C ps
REMOTE

echo "== 4. check HTTPS from here (the certificate must be valid: no -k)"
code=000
for i in $(seq 1 18); do code=$(curl -s -o /dev/null -w '%{http_code}' "https://$DOMAIN/health" || true); [ "$code" = 200 ] && break; sleep 10; done
echo "https://$DOMAIN/health -> HTTP $code"
[ "$code" = 200 ] && echo "DONE.  App: https://$DOMAIN/    MCP endpoint: https://$DOMAIN/mcp" || { echo "not reachable yet: see 'docker compose logs caddy' on the server"; exit 1; }
