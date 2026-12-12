---

description: "Tarefas da integração da API com a Pluggy (spike, sandbox, somente leitura)"
---

# Tarefas: Integração da API com a Pluggy (spike, sandbox, somente leitura)

**Entrada**: documentos em `specs/007-pluggy-integration/` ([plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/api.md](./contracts/api.md), [quickstart.md](./quickstart.md))

**Testes**: exigidos pela spec (RF-013): testes de comportamento com a Pluggy simulada e testes de integração no sandbox.

**Regras que valem para todas as tarefas**: limites da constitution (arquivo ≤ 350 linhas, função ≤ 30, complexidade ≤ 4); sem `# noqa` nem `# type: ignore`; nunca gravar credenciais, apiKey ou tokens em código, log ou teste; somente leitura.

## Formato: `[ID] [P?] [História] Descrição`

- **[P]**: pode rodar em paralelo (arquivos diferentes, sem dependência pendente)
- Caminhos relativos à raiz do repositório

## Fase 1: Setup

- [X] T001 Adicionar `httpx` como dependência de runtime em `api/pyproject.toml` (justificativa no [plan.md](./plan.md)), atualizar `api/uv.lock` e confirmar que `pip-audit` passa

## Fase 2: Fundação (bloqueia todas as histórias)

- [X] T002 [P] Criar `ApiError` (código estável + mensagem em português) e a view de erro `{"error","message"}` em `api/src/fine_api/views/pluggy.py`, com os códigos da tabela de [research.md](./research.md#5-erros-padronizados)
- [X] T003 Criar `PluggyClient` em `api/src/fine_api/models/pluggy_client.py`: leitura de `PLUGGY_CLIENT_ID`, `PLUGGY_CLIENT_SECRET` e `PLUGGY_BASE_URL` do ambiente, `POST /auth`, cache da apiKey em memória (renovar com margem de 5 min antes de 2 h e ao receber `401`), cabeçalho `X-API-KEY`, e tradução dos erros da Pluggy para `ApiError` (RF-001, RF-002, RF-010, RF-011). Se o arquivo passar de ~300 linhas, separar a autenticação em `api/src/fine_api/models/pluggy_auth.py`
- [X] T004 Registrar o `PluggyClient` como dependência do FastAPI (permite `dependency_overrides` nos testes) e o handler de `ApiError` em `api/src/fine_api/app.py`
- [X] T005 [P] Criar helper de teste em `api/tests/pluggy_fakes.py` com `httpx.MockTransport` que simula `/auth`, `/connect_token`, `/accounts`, `/investments`, `/v2/transactions` e contador de chamadas, e fixture em `api/tests/conftest.py` que injeta o cliente simulado

**Checkpoint**: cliente autentica e erros são padronizados; histórias podem começar.

## Fase 3: História 1 — Conectar-se à Pluggy com segurança (P1)

**Objetivo**: autenticar com credenciais do ambiente e reaproveitar a apiKey.

**Teste independente**: duas chamadas seguidas geram uma única autenticação; apiKey expirada é renovada; credenciais ausentes/rejeitadas dão erro claro sem vazar segredo.

- [X] T006 [US1] Testes de comportamento em `api/tests/test_pluggy_auth.py`, exercitados pelo endpoint `POST /pluggy/connect-token` com a Pluggy simulada: reaproveitamento (CS-002), renovação após expirar (relógio injetável), credenciais ausentes → `503 pluggy_not_configured`, rejeitadas → `503 pluggy_auth_failed`, e corpo de erro sem o segredo (RF-010)
- [X] T007 [US1] Garantir em `api/src/fine_api/models/pluggy_client.py` o comportamento coberto por T006 (relógio injetável, erros tipados), corrigindo o que os testes apontarem

**Checkpoint**: autenticação validada (US1).

## Fase 4: História 2 — Token de conexão (P1)

**Objetivo**: o app obtém um connect token.

**Teste independente**: `POST /pluggy/connect-token` devolve `access_token` e nenhuma credencial.

- [X] T008 [P] [US2] Modelo `ConnectToken` (`access_token`, conforme [data-model.md](./data-model.md) `ConnectToken.access_token`) em `api/src/fine_api/models/connect_token.py`
- [X] T009 [P] [US2] Testes em `api/tests/test_pluggy_connect.py`: `200` com token; corpo com `item_id` repassa `itemId` à Pluggy; `PLUGGY_WEBHOOK_URL` definida vai em `options.webhookUrl` (não na raiz); falha da Pluggy → `502 pluggy_unavailable`; `429` → `503 pluggy_rate_limited`
- [X] T010 [US2] Caso de uso `api/src/fine_api/use_cases/create_connect_token.py` e método `create_connect_token` no `PluggyClient` (`POST /connect_token`, `options` conforme [research.md](./research.md#2-connect-token)) (RF-003)
- [X] T011 [US2] Controller `api/src/fine_api/controllers/pluggy_connect.py` (`POST /pluggy/connect-token`, [contracts/api.md](./contracts/api.md)) e registro em `api/src/fine_api/app.py`; permitir o método POST no CORS se necessário

**Checkpoint**: US1 e US2 funcionam de forma independente.

## Fase 5: História 3 — Contas, transações e investimentos (P1)

**Objetivo**: ler dados de um item no modelo do Fine.

**Teste independente**: com o item do "Pluggy Bank" (ou simulado), as três leituras retornam modelos do Fine, sem campos crus.

- [X] T012 [P] [US3] Modelo `Account` em `api/src/fine_api/models/account.py` com mapeamento da Pluggy, respeitando `Account.kind`, `Account.name` e `Account.balance` de [data-model.md](./data-model.md)
- [X] T013 [P] [US3] Modelo `Transaction` em `api/src/fine_api/models/transaction.py`, respeitando `Transaction.direction`, `Transaction.amount` e `Transaction.date` de [data-model.md](./data-model.md)
- [X] T014 [P] [US3] Modelo `Investment` em `api/src/fine_api/models/investment.py`, respeitando `Investment.kind` (tipos desconhecidos viram `other`) e `Investment.value` de [data-model.md](./data-model.md)
- [X] T015 [P] [US3] Testes em `api/tests/test_pluggy_items.py`: contas e investimentos (inclusive com várias páginas e item vazio → lista vazia); transações de todas as contas seguindo o cursor `next` até `null` (CS-003); `404 item_not_found`; item com consentimento expirado → `409 item_unavailable`; resposta sem campos crus da Pluggy (CS-001)
- [X] T016 [US3] Métodos de leitura paginada no `PluggyClient` (`GET /accounts`, `GET /investments` por `page`; `GET /v2/transactions` por cursor, com teto de páginas), em função própria para manter complexidade ≤ 4; se o arquivo crescer demais, mover para `api/src/fine_api/models/pluggy_pagination.py` (RF-004, RF-005, RF-006)
- [X] T017 [P] [US3] Casos de uso `api/src/fine_api/use_cases/list_accounts.py`, `list_transactions.py` e `list_investments.py` (um por arquivo)
- [X] T018 [US3] Controller `api/src/fine_api/controllers/pluggy_items.py` com as três rotas `GET /pluggy/items/{item_id}/...` e views de resposta em `api/src/fine_api/views/pluggy.py`; registro em `api/src/fine_api/app.py`
- [ ] T019 [US3] Confirmar no sandbox os pontos "confirmar" de [research.md](./research.md) (unidade de `balance`, nome do campo do connect token, parâmetro e campo do cursor da v2) rodando T023 e ajustando mapeamentos e `research.md`

**Checkpoint**: leituras funcionam no modelo do Fine (US3).

## Fase 6: História 4 — Webhook (P2)

**Objetivo**: receber e registrar eventos da Pluggy.

**Teste independente**: eventos `item/created`, `item/updated` e `item/error` retornam `200` e geram registro; corpo malformado retorna `400`.

- [X] T020 [P] [US4] Modelo `PluggyEvent` em `api/src/fine_api/models/pluggy_event.py`, com `PluggyEvent.event`, `PluggyEvent.event_id` e `PluggyEvent.item_id` conforme [data-model.md](./data-model.md)
- [X] T021 [P] [US4] Testes em `api/tests/test_pluggy_webhook.py` (usando `caplog`): os 3 eventos (CS-004); evento desconhecido bem formado → `200`; malformado → `400 invalid_event`; com `PLUGGY_WEBHOOK_SECRET` definido, cabeçalho ausente/incorreto → `401`, correto → `200`; o registro contém tipo, `eventId` e `itemId` e não o corpo completo
- [X] T022 [US4] Caso de uso `api/src/fine_api/use_cases/register_pluggy_event.py` (apenas log estruturado) e controller `api/src/fine_api/controllers/pluggy_webhook.py` (`POST /pluggy/webhook`, segredo comparado em tempo constante com `hmac.compare_digest`); registro em `api/src/fine_api/app.py` (RF-008)

**Checkpoint**: todas as histórias funcionam.

## Fase 7: Testes de integração e acabamento

- [X] T023 [P] Testes `@pytest.mark.integration` em `api/tests/test_pluggy_integration.py`: autenticação, connect token, e leitura de contas, transações e investimentos de um item do conector "Pluggy Bank" criado no próprio teste via `POST /items` e removido no fim (`DELETE /items/{id}`); credenciais só do ambiente (RF-012, RF-013)
- [X] T024 [P] Documentar as variáveis de ambiente de [contracts/api.md](./contracts/api.md) em `api/README.md` e `.env.example` (se existir), sem valores reais
- [ ] T025 Rodar o quality gate completo (ruff, ruff format, pyright strict, pytest com cobertura ≥ 85%, bandit, pip-audit, `scripts/check_limits.py`) e executar o [quickstart.md](./quickstart.md); corrigir a causa de qualquer falha, sem afrouxar regra
- [X] T026 Revisar que nenhum log, erro ou teste contém apiKey, `clientSecret` ou connect token (CS-005) e que nenhuma rota da API altera itens, contas ou dados do usuário na Pluggy; só `POST /auth` e `POST /connect_token` são chamadas não-GET (RF-009); `POST /items` e `DELETE /items` existem apenas no teste de integração do sandbox

## Dependências e ordem de execução

- Setup (T001) → Fundação (T002–T005) → histórias → Fase 7.
- US1 depende da Fundação; como seus testes (T006) passam pelo endpoint `POST /pluggy/connect-token`, eles só ficam verdes depois de T010–T011 (US2); por isso T006 é escrito primeiro, e T007 roda após T011. US2 depende de US1 (autenticação); US3 depende da Fundação e de T003; US4 é independente das demais (só precisa de T002 e T004).
- T019 depende de T023 (e de credenciais do sandbox).
- Dentro de cada história: testes antes da implementação; modelos antes de casos de uso; casos de uso antes do controller.
- `api/src/fine_api/app.py` é editado em T004, T011, T018 e T022: sem paralelismo entre eles.

## Oportunidades de paralelismo

- Fundação: T002 e T005 em paralelo.
- US2: T008 e T009. US3: T012–T015 e T017. US4: T020 e T021.
- US4 pode andar em paralelo com US2 e US3 por outra pessoa.
- Fase 7: T023 e T024.

## Estratégia de implementação

1. **MVP**: Setup + Fundação + US1 + US2 + US3 (leitura de ponta a ponta, o objetivo do spike).
2. Entregar US4 (webhook) em seguida.
3. Fechar com integração no sandbox (T023, T019) e quality gate (T025).
