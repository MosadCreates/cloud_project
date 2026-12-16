#!/usr/bin/env bash
# Shared setup for the MCP scripts (sourced, not run directly).
# It reads the AWS state of the CORE deployment (aws/state.env and the .pem key created by
# Milestone_C/aws/01_network_and_ec2.sh) from STATE_DIR, finds the instance's current public IP
# and prepares the SSH command. Default STATE_DIR: ~/Milestone_C/aws (change with STATE_DIR=...).
MCP_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE_DIR="${STATE_DIR:-$HOME/Milestone_C/aws}"
[ -e "$STATE_DIR/state.env" ] || { echo "state.env not found in $STATE_DIR - deploy the core project first, or set STATE_DIR=..."; exit 1; }
source "$STATE_DIR/state.env"
export AWS_DEFAULT_REGION="$REGION"
aws sts get-caller-identity >/dev/null 2>&1 || { echo "No valid AWS credentials (is the lab session still running?)"; exit 1; }
IP=$(aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
[ -n "$IP" ] && [ "$IP" != "None" ] || { echo "instance has no public IP - is it running?"; exit 1; }
KEY="$STATE_DIR/$KEY_NAME.pem"
SSH=(ssh -i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 "ec2-user@$IP")
EVID="$MCP_ROOT/evidence"; mkdir -p "$EVID"
MYIP="$(curl -s https://checkip.amazonaws.com | tr -d '\n')/32"
# make sure this CloudShell can SSH (the rule may be missing after a new CloudShell session)
aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP" >/dev/null 2>&1 || true
cd "$MCP_ROOT/aws"
