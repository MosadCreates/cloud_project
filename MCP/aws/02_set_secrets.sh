#!/usr/bin/env bash
# Bonus step 2 - put the secrets on the SERVER (never in Git, never in chat).
# It asks you to type two values with the typing hidden:
#   * your Gemini API key (free)      * your DuckDNS token (free)
# It also creates one random token per user (staff1, manager1) for the MCP server.
# The tokens are saved in CloudShell in aws/mcp_tokens.txt (mode 600, ignored by Git):
# you need them to add the connector in Claude, Codex and MCP Inspector.
# Run in CloudShell:  cd ~/MCP/aws && bash 02_set_secrets.sh
set -euo pipefail
BONUS_AWS="$(cd "$(dirname "$0")" && pwd)"
source "$BONUS_AWS/lib.sh"
DOMAIN="${MCP_DOMAIN:-team16-inventory.duckdns.org}"
TOKENS_FILE="$BONUS_AWS/mcp_tokens.txt"

# Paste with Ctrl+Shift+V (or right-click > Paste); nothing is shown while pasting.
# Instead of the values, only their LENGTH is printed so you can see the paste worked.
GEMINI=""; DUCK=""
while [ -z "$GEMINI" ]; do read -rsp "Gemini API key (hidden, paste then Enter): " GEMINI; echo; GEMINI="$(printf '%s' "$GEMINI" | tr -d '[:space:]')"; echo "  received ${#GEMINI} characters"; done
while [ -z "$DUCK" ]; do read -rsp "DuckDNS token (hidden, paste then Enter): " DUCK; echo; DUCK="$(printf '%s' "$DUCK" | tr -d '[:space:]')"; echo "  received ${#DUCK} characters"; done

if [ ! -f "$TOKENS_FILE" ]; then
  ( umask 077; printf 'staff1:%s\nmanager1:%s\n' "$(openssl rand -hex 24)" "$(openssl rand -hex 24)" > "$TOKENS_FILE" )
  echo "created new tokens in $TOKENS_FILE"
else
  echo "re-using the tokens already in $TOKENS_FILE"
fi
API_TOKENS="$(paste -sd, "$TOKENS_FILE")"

# send the values on stdin (not on a command line) into a private temporary file on the server
printf '%s\n%s\n%s\n%s\n' "$GEMINI" "$DUCK" "$API_TOKENS" "$DOMAIN" | "${SSH[@]}" 'umask 077; cat > /tmp/bonus_secrets.in'
"${SSH[@]}" 'bash -s' <<'REMOTE'
set -euo pipefail
cd ~/inventory
{ read -r GEMINI; read -r DUCK; read -r TOKENS; read -r DOMAIN; } < /tmp/bonus_secrets.in
rm -f /tmp/bonus_secrets.in
set_kv() { grep -v "^$1=" .env > .env.new || true; printf '%s=%s\n' "$1" "$2" >> .env.new; mv .env.new .env; }
set_kv GEMINI_API_KEY "$GEMINI"
set_kv DUCKDNS_TOKEN "$DUCK"
set_kv API_TOKENS "$TOKENS"
set_kv MCP_DOMAIN "$DOMAIN"
set_kv AGENT_MODEL "gemini-3.5-flash-lite"
chmod 600 .env
echo "stored in ~/inventory/.env: GEMINI_API_KEY, DUCKDNS_TOKEN, API_TOKENS, MCP_DOMAIN, AGENT_MODEL (values not shown)"
REMOTE
echo "MCP address will be: https://$DOMAIN/mcp"
