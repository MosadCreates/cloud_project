#!/usr/bin/env bash
# Bonus - point the free DuckDNS name at this server's CURRENT public IP.
# The IP changes every time the instance is stopped and started, so run this after every restart
# (03_deploy_bonus.sh runs it for you). The update is sent FROM the server, so DuckDNS records the
# server's own public IP. The token is read on the server from ~/inventory/.env and is never printed.
set -euo pipefail
BONUS_AWS="$(cd "$(dirname "$0")" && pwd)"
source "$BONUS_AWS/lib.sh"
"${SSH[@]}" 'bash -s' <<'REMOTE'
set -euo pipefail
cd ~/inventory
DOMAIN=$(grep '^MCP_DOMAIN=' .env | cut -d= -f2)
TOKEN=$(grep '^DUCKDNS_TOKEN=' .env | cut -d= -f2)
[ -n "$DOMAIN" ] && [ -n "$TOKEN" ] || { echo "MCP_DOMAIN / DUCKDNS_TOKEN missing: run 02_set_secrets.sh first"; exit 1; }
ANSWER=$(curl -s "https://www.duckdns.org/update?domains=${DOMAIN%.duckdns.org}&token=$TOKEN&ip=")
echo "DuckDNS answered: $ANSWER   (OK = updated, KO = wrong name or token)"
echo "server public IP: $(curl -s https://checkip.amazonaws.com)"
[ "$ANSWER" = "OK" ]
REMOTE
