#!/usr/bin/env bash
# Bonus step 1 - open port 443 (HTTPS) in the security group.
# Port 80 is already open (the free certificate authority uses it once to check the domain).
# Run in CloudShell:  cd ~/MCP/aws && bash 01_open_443.sh
set -euo pipefail
BONUS_AWS="$(cd "$(dirname "$0")" && pwd)"
source "$BONUS_AWS/lib.sh"

if aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 443 --cidr 0.0.0.0/0 >/dev/null 2>/tmp/sg_err; then
  echo "port 443 is now open to the internet"
elif grep -q Duplicate /tmp/sg_err; then
  echo "port 443 was already open"
else
  cat /tmp/sg_err; exit 1
fi
echo "== inbound rules now (still no rule for 5432):"
aws ec2 describe-security-groups --group-ids "$SG" --query 'SecurityGroups[0].IpPermissions[].{Port:FromPort,Cidr:IpRanges[].CidrIp}' --output json
