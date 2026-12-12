# Pesquisa: integração com a Pluggy

Fonte: https://docs.pluggy.ai (consultada em 2026-12-12). Itens marcados "confirmar" não estavam claros na documentação e devem ser verificados no teste de integração.

## 1. Autenticação

- **Decisão**: `POST /auth` com `clientId` e `clientSecret` no corpo; a resposta traz `apiKey`, enviada depois no cabeçalho `X-API-KEY`. Cache em memória com validade de 2 h; renovar com margem (ex.: após 1 h 55 min) ou ao receber `401`.
- **Justificativa**: a apiKey expira em 2 h; autenticar a cada chamada é desperdício. `clientSecret` expirado (180 dias) retorna `401` com `CLIENT_SECRET_EXPIRED`, mapeado para erro de configuração.
- **Alternativas**: autenticar a cada chamada (rejeitado: lento e fere RF-002); cache em disco/banco (rejeitado: segredo em repouso, fora do escopo).
- Base URL: `https://api.pluggy.ai` (configurável por variável opcional para testes).

## 2. Connect token

- **Decisão**: `POST /connect_token` com a apiKey; resposta com `accessToken` (confirmar nome do campo). Validade de 30 min, um por conexão. `clientUserId` e `webhookUrl` vão dentro de `options`, nunca na raiz (campos na raiz são descartados em silêncio). Neste spike o corpo é opcional: o endpoint aceita `itemId` (atualizar item existente) e envia `options.webhookUrl` se a variável `PLUGGY_WEBHOOK_URL` estiver definida.
- **Alternativas**: devolver a apiKey ao app (rejeitado: viola a constitution III).

## 3. Leitura de dados

- **Contas**: `GET /accounts?itemId=` — paginada (`page`, `pageSize` ≤ 500, `total`, `totalPages`, `results`). Campos: `id`, `type` (`BANK`/`CREDIT`), `subtype`, `name`, `balance`, `currencyCode`. Unidade de `balance` (reais ou centavos) a confirmar no sandbox; os exemplos da doc usam valores decimais.
- **Investimentos**: `GET /investments?itemId=` — paginada igual. Campos: `id`, `type` (`COE`, `EQUITY`, `ETF`, `FIXED_INCOME`, `MUTUAL_FUND`, `SECURITY`, `OTHER`), `name`, `balance`, `currencyCode`. `value` não é definido na doc: usar `balance`.
- **Transações**: `GET /transactions` (paginação por `page`) está **deprecated e some em 2026-12-31**. **Decisão**: usar `GET /v2/transactions?accountId=`, com paginação por cursor: seguir o campo `next` até ser `null`; sem `page`/`totalPages`. Parâmetro exato do cursor e nome da lista de resultados na resposta v2 (confirmar no sandbox; a referência v2 não carregou na pesquisa). Campos úteis: `id`, `accountId`, `date`, `description`, `amount`, `currencyCode`, `type` (`CREDIT`/`DEBIT`).
- **Itens com muitas páginas**: o cliente percorre todas, com teto de páginas de segurança para evitar laço infinito.
- **Alternativas**: usar `/transactions` (rejeitado: será removido em 19 dias); expor a paginação ao chamador (rejeitado: a spec pede todas as transações).

## 4. Webhook

- **Eventos**: `item/created`, `item/updated`, `item/error` (a Pluggy também envia outros, como `item/deleted`, `item/waiting_user_input`, `transactions/*`). Payload: `event`, `eventId`, `clientId`, `itemId`, `triggeredBy`.
- **Resposta**: `2xx` em até 10 s; processar depois. `400/401/403/404/405` não são reenviados; use `5xx` só para falha temporária.
- **Decisão**: `POST /pluggy/webhook` valida o corpo; se `event` for desconhecido, responde `200` e registra; se o corpo for malformado, `400`. Registra `event`, `eventId` e `itemId` (nunca o payload completo). Como o mesmo evento pode chegar mais de uma vez, o registro é idempotente por natureza (só log).
- **Autenticação do webhook**: a Pluggy permite cabeçalho secreto (resposta `401` se ausente) e assinatura `X-Pluggy-Signature` (HMAC-SHA256 sobre `"<t>.<corpo bruto>"`, rejeitando `t` com mais de 5 min). **Decisão**: no spike, validar um cabeçalho secreto opcional (`PLUGGY_WEBHOOK_SECRET`; se definido, exigir e comparar em tempo constante). Assinatura HMAC fica para a issue de persistência. Sem o segredo configurado, o endpoint aceita tudo e isso é avisado no quickstart (ok em sandbox).
- **Alternativas**: filtrar por IP (insuficiente sozinho, segundo a doc).

## 5. Erros padronizados

| Situação na Pluggy | Resposta do Fine |
|---|---|
| Credenciais ausentes/rejeitadas | `503` `pluggy_not_configured` / `pluggy_auth_failed` |
| Item inexistente/sem acesso (`404`/`403`) | `404` `item_not_found` |
| Consentimento expirado/revogado ou item em erro | `409` `item_unavailable` (estado, não falha) |
| `429` | `503` `pluggy_rate_limited` |
| `5xx`/timeout/rede | `502` `pluggy_unavailable` |

Corpo de erro: `{"error": "<código>", "message": "<texto em português>"}`, sem repassar a resposta crua.

## 6. Testes

- **Sem rede**: `httpx.MockTransport` injetado no cliente via dependência do FastAPI (`app.dependency_overrides`); a Pluggy é fronteira externa, não colaborador próprio (constitution VII).
- **Integração**: `@pytest.mark.integration`, puladas sem credenciais (já tratado em `tests/conftest.py`). Item do sandbox criado via `POST /items` com o conector "Pluggy Bank" (credenciais fictícias do sandbox, `user-ok`/`password-ok` — confirmar na doc) **dentro do teste**, usando a apiKey, e apagado no fim (`DELETE /items/{id}`). Isso é escrita só no sandbox da Pluggy, não no banco do usuário; fica restrito ao teste e não vira endpoint da API (princípio I).
- Cobertura ≥ 85% mantida pelos testes sem rede.

## 7. Dependência HTTP

- **Decisão**: `httpx` (async). **Alternativas**: `requests` (síncrono, bloqueia o loop), `aiohttp` (sem `MockTransport`). Verificar `pip-audit`.
