# Quickstart: validar a integração com a Pluggy

Contratos em [contracts/api.md](./contracts/api.md); modelos em [data-model.md](./data-model.md).

## Pré-requisitos

- Aplicação de sandbox na Pluggy; credenciais em variáveis de ambiente (nunca em arquivo):
  `export PLUGGY_CLIENT_ID=... PLUGGY_CLIENT_SECRET=...`

## 1. Testes sem rede

```bash
cd api && uv run pytest
```

Esperado: todos passam, cobertura ≥ 85%, testes de integração pulados.

## 2. Testes de integração (sandbox)

```bash
cd api && uv run pytest -m integration
```

Esperado: autenticação, connect token e leitura de contas, transações e investimentos de um item do conector "Pluggy Bank" passam.

## 3. Manual

```bash
cd api && uv run fine-api
curl -X POST localhost:8000/pluggy/connect-token
curl localhost:8000/pluggy/items/<itemId>/accounts
curl -X POST localhost:8000/pluggy/webhook -H 'content-type: application/json' \
  -d '{"event":"item/updated","eventId":"e1","itemId":"<itemId>"}'
```

Esperado: token, lista de contas no modelo do Fine e `{"received": true}` com o evento no log.

## 4. Quality gate

```bash
cd api && uv run ruff check . && uv run ruff format --check . && uv run pyright && uv run bandit -r src && uv run pip-audit
```
