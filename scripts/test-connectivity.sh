#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_DEFAULT_REGION=$(terraform -chdir=terraform output -raw region)
mode=${1:-baseline}
case "$mode" in baseline|return|blackhole|segmentation|security) ;; *) echo "Invalid mode" >&2; exit 2;; esac
ids=$(terraform -chdir=terraform output -json instance_ids)
failed=0
for src in prod dev onprem; do
  id=$(jq -er --arg s "$src" '.[$s]' <<< "$ids")
  for dst in prod dev onprem; do
    [[ $src == "$dst" ]] && continue
    case "$dst" in prod) ip=10.10.1.10;; dev) ip=10.20.1.10;; onprem) ip=10.100.1.10;; esac
    expected=allow
    [[ $src != onprem && $dst != onprem ]] && expected=deny
    if [[ $mode == segmentation ]]; then expected=allow; fi
    if [[ $mode == return || $mode == blackhole ]]; then expected=deny; fi
    ep=$expected; eh=$expected
    if [[ $mode == security && $dst == onprem ]]; then eh=deny; fi
    cmd="command -v ping >/dev/null && command -v curl >/dev/null || exit 3; systemctl is-active --quiet network-lab || exit 3; if ping -c 2 -W 2 $ip >/dev/null 2>&1; then echo PING=allow; else echo PING=deny; fi; body=\$(curl -fsS --connect-timeout 4 --max-time 6 http://$ip:8080); rc=\$?; if [ \$rc -eq 0 ]; then if [ \"\$body\" = 'Hello from $dst' ]; then echo HTTP=allow; else echo HTTP=unexpected; fi; else case \$rc in 7|28) echo HTTP=deny;; *) echo HTTP=error-\$rc;; esac; fi"
    cid=$(aws ssm send-command --instance-ids "$id" --document-name AWS-RunShellScript --parameters "$(jq -nc --arg c "$cmd" '{commands:[$c]}')" --query Command.CommandId --output text)
    aws ssm wait command-executed --command-id "$cid" --instance-id "$id"
    result=$(aws ssm get-command-invocation --command-id "$cid" --instance-id "$id" --query StandardOutputContent --output text)
    echo "$(date -u +%FT%TZ) $src -> $dst expected ping=$ep http=$eh"
    echo "$result"
    if ! grep -qx "PING=$ep" <<< "$result" || ! grep -qx "HTTP=$eh" <<< "$result"; then echo MISMATCH; failed=1; fi
  done
done
exit "$failed"
