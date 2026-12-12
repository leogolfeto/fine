#!/usr/bin/env bash
# Troca o estado da fábrica numa issue: remove as labels factory:* e aplica a nova.
# Uso: factory-state.sh <número-da-issue> <estado>
# Estados: triage | awaiting-answer | planned | implementing | in-review | needs-human | done
set -euo pipefail

issue="$1"
state="$2"
states=(triage awaiting-answer planned implementing in-review needs-human done)

for name in "${states[@]}"; do
  gh label create "factory:$name" --color 5319e7 --force >/dev/null
  if [ "$name" != "$state" ]; then
    gh issue edit "$issue" --remove-label "factory:$name" >/dev/null 2>&1 || true
  fi
done

gh issue edit "$issue" --add-label "factory:$state" >/dev/null
