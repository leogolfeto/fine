#!/usr/bin/env bash
# Gera a seção "Evidências" dos PRs de código da fábrica, em markdown:
# resultado de cada check do quality gate, resumo dos testes e prints das telas
# (mobile e desktop) do build web, com a API rodando de verdade.
# Os prints ficam na branch "evidencias" e também no artifact do workflow.
#
# Uso: factory-evidence.sh <número-da-issue> <arquivo-de-saída.md>
set -euo pipefail

issue="$1"
output="$2"
work="$RUNNER_TEMP/evidencias"
prints="$work/prints"
run_url="$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID"
mkdir -p "$prints"

check() {
  local label="$1"; shift
  if "$@" > "$work/$label.log" 2>&1; then echo "| $label | ✅ passou |"; else echo "| $label | ❌ falhou |"; fi
}

check_integration() {
  local log="$work/integracao.log" status=0
  uv run --directory api pytest -q -m integration --no-cov -rs > "$log" 2>&1 || status=$?
  if [ "$status" -eq 5 ]; then echo "| integração Pluggy (sandbox) | ➖ sem testes de integração |"
  elif [ "$status" -ne 0 ]; then echo "| integração Pluggy (sandbox) | ❌ falhou |"
  elif grep -q "passed" "$log"; then echo "| integração Pluggy (sandbox) | ✅ passou |"
  else echo "| integração Pluggy (sandbox) | ➖ pulado (sem credenciais) |"; fi
}

write_quality_gate() {
  echo "### Quality gate"
  echo
  echo "| Check | Resultado |"
  echo "|---|---|"
  check ruff uv run --directory api ruff check . ../scripts
  check pyright uv run --directory api pyright
  check pytest uv run --directory api pytest -q
  check eslint npm --prefix app run lint
  check tsc npm --prefix app run typecheck
  check limites uv run --directory api python ../scripts/check_limits.py
  check_integration
  echo
  echo "<details><summary>Saída do pytest (testes e cobertura)</summary>"
  echo
  echo '```'
  grep -E "passed|failed|error|TOTAL|coverage" "$work/pytest.log" | tail -n 15 || true
  echo '```'
  echo "</details>"
  echo
}

start_services() {
  FINE_CORS_ORIGINS=http://127.0.0.1:4173 uv run --directory api fine-api > "$work/api.log" 2>&1 &
  (cd app && EXPO_PUBLIC_API_URL=http://127.0.0.1:8000 npx expo export --platform web --output-dir dist) > "$work/export.log" 2>&1
  npx --yes serve -s app/dist -l 4173 > "$work/serve.log" 2>&1 &
  for _ in $(seq 60); do
    curl -sf http://127.0.0.1:4173 >/dev/null && curl -sf http://127.0.0.1:8000/health >/dev/null && return 0
    sleep 1
  done
  return 1
}

publish_prints() {
  local folder="$issue/$GITHUB_RUN_ID" tree="$work/branch"
  if git fetch -q origin evidencias 2>/dev/null; then
    git worktree add -q "$tree" FETCH_HEAD
  else
    git worktree add -q --detach "$tree" && git -C "$tree" switch -q --orphan evidencias-tmp
  fi
  mkdir -p "$tree/$folder" && cp "$prints"/*.png "$tree/$folder/"
  git -C "$tree" add "$folder"
  git -C "$tree" commit -q -m "evidências da issue #$issue (run $GITHUB_RUN_ID)"
  git -C "$tree" push -q origin HEAD:refs/heads/evidencias
  echo "$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/blob/evidencias/$folder"
}

write_screens() {
  echo "### Telas"
  echo
  if ! start_services || ! uv run --directory api python ../scripts/capture_screens.py http://127.0.0.1:4173 "$prints" > "$work/capture.log" 2>&1; then
    echo "❌ Não foi possível gerar os prints. Veja os logs do [workflow]($run_url)."
    return 0
  fi
  local base
  base=$(publish_prints)
  echo "| Tela | Mobile | Desktop |"
  echo "|---|---|---|"
  for mobile in "$prints"/*-mobile.png; do
    local name
    name=$(basename "$mobile" -mobile.png)
    echo "| $name | <img src=\"$base/$name-mobile.png?raw=true\" width=\"240\"> | <img src=\"$base/$name-desktop.png?raw=true\" width=\"480\"> |"
  done
  echo
}

{
  echo "## Evidências"
  echo
  echo "Geradas automaticamente pela fábrica no [workflow]($run_url) (logs e prints também no artifact \`evidencias\`)."
  echo
  write_quality_gate
  write_screens
} > "$output"
