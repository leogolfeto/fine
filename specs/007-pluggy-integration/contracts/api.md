# Contrato HTTP da API

Todos os erros: `{"error": "<código>", "message": "<texto>"}`. Códigos em [research.md](../research.md#5-erros-padronizados).

## POST /pluggy/connect-token

Corpo opcional: `{"item_id": "<uuid>"}` (atualizar item existente).

- `200`: `{"access_token": "<token>"}`
- `503`: `pluggy_not_configured` | `pluggy_auth_failed` | `pluggy_rate_limited`
- `502`: `pluggy_unavailable`

## GET /pluggy/items/{item_id}/accounts

- `200`: `{"accounts": [Account]}` (todas as páginas)
- `404`: `item_not_found` · `409`: `item_unavailable` · `502`/`503` como acima

## GET /pluggy/items/{item_id}/transactions

Percorre todas as contas do item e todas as páginas de cada uma.

- `200`: `{"transactions": [Transaction]}`
- Erros como acima.

## GET /pluggy/items/{item_id}/investments

- `200`: `{"investments": [Investment]}`
- Erros como acima.

## POST /pluggy/webhook

Corpo (campos usados): `{"event": "item/updated", "eventId": "<uuid>", "itemId": "<uuid>"}`. Se `PLUGGY_WEBHOOK_SECRET` estiver definido, exige o cabeçalho `X-Webhook-Secret` igual ao valor (comparação em tempo constante); caso contrário, `401`.

- `200`: `{"received": true}` (evento conhecido ou desconhecido, bem formado)
- `400`: `invalid_event` (corpo malformado)
- `401`: `unauthorized` (segredo ausente/incorreto)

Efeito: registra `event`, `eventId` e `itemId` em log. Nada mais.

## Variáveis de ambiente

| Variável | Obrigatória | Uso |
|---|---|---|
| `PLUGGY_CLIENT_ID` | sim | autenticação |
| `PLUGGY_CLIENT_SECRET` | sim | autenticação |
| `PLUGGY_BASE_URL` | não | padrão `https://api.pluggy.ai` |
| `PLUGGY_WEBHOOK_URL` | não | enviada em `options.webhookUrl` do connect token |
| `PLUGGY_WEBHOOK_SECRET` | não | cabeçalho secreto do webhook |
