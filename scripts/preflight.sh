#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
for id in $(terraform -chdir=terraform output -json instance_ids | jq -r '.[]'); do
  cmd='set -e; command -v ping; command -v curl; command -v tcpdump; systemctl is-active network-lab; curl -fsS http://127.0.0.1:8080; ss -lnt'
  cid=$(aws ssm send-command --instance-ids "$id" --document-name AWS-RunShellScript --parameters "$(jq -nc --arg c "$cmd" '{commands:[$c]}')" --query Command.CommandId --output text)
  aws ssm wait command-executed --command-id "$cid" --instance-id "$id"
  aws ssm get-command-invocation --command-id "$cid" --instance-id "$id" --query StandardOutputContent --output text
 done
