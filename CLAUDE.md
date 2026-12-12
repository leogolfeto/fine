# Fine: regras para agentes

Monorepo do Fine: `api/` (FastAPI + uv) e `app/` (Expo). Leia antes de mudar código:

- **Constitution (autoridade máxima):** [.specify/memory/constitution.md](.specify/memory/constitution.md). Em caso de conflito, ela prevalece.
- **Padrões de código:** [docs/padroes-de-codigo.md](docs/padroes-de-codigo.md). Limites de linhas e complexidade, casos de uso + MVC, KISS e DRY, testes de comportamento.
- **Design system do app:** [docs/design-system/circle.design.md](docs/design-system/circle.design.md). Toda tela e componente do `app/` usa os tokens desse arquivo (cores, tipografia, radius, spacing e componentes). Veja as regras de uso em [docs/padroes-de-codigo.md](docs/padroes-de-codigo.md#design-system-do-app).
- **Produto:** somente leitura (nenhuma ação financeira) e sem recomendação de ativos.

## Fluxo com Spec Kit

Toda mudança segue as skills do Spec Kit em `.claude/skills/`: `/speckit-specify` → `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → `/speckit-implement`. Os artefatos ficam em `specs/<número>-<feature>/` e são escritos em português. Na fábrica ([docs/fabrica.md](docs/fabrica.md)), o número é o da issue. Não edite `.specify/scripts/` nem `.claude/skills/speckit-*`: são gerados pelo CLI `specify`.

## Telas e evidências

Toda tela nova ou alterada do app deve estar registrada em `app/screens.json` (nome, `path` e `wait_for`). A fábrica usa esse arquivo para tirar os prints mobile e desktop que vão no PR (ver [docs/fabrica.md](docs/fabrica.md)).

## Integração com a Pluggy

- A documentação oficial está em https://docs.pluggy.ai (o agente da fábrica pode lê-la).
- Testes que chamam a Pluggy de verdade usam `@pytest.mark.integration` e só rodam com `PLUGGY_CLIENT_ID` e `PLUGGY_CLIENT_SECRET` definidos (sandbox). Os demais testes simulam a Pluggy, sem rede.
- Nunca grave credenciais em arquivos, logs ou testes; leia sempre das variáveis de ambiente.

## Quality gate

O Stop hook do Claude Code ([.claude/settings.json](.claude/settings.json)) roda [scripts/claude_stop_gate.py](scripts/claude_stop_gate.py) ao fim de cada turno, só nas partes que mudaram:

- `api/` ou `scripts/`: ruff, ruff format, pyright strict e pytest (cobertura ≥ 85%).
- `app/`: ESLint e `tsc`.
- Qualquer mudança: limites de linhas.

Se algo falhar, o turno não termina: corrija a causa, sem afrouxar regra, sem `# noqa`, `# type: ignore` ou `eslint-disable`. Depois de 3 bloqueios seguidos, o hook libera para revisão humana.
