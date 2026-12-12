# fine-api

API do Fine em FastAPI, organizada em casos de uso + MVC. Veja o [README da raiz](../README.md) e os [padrões de código](../docs/padroes-de-codigo.md).

## Integração com a Pluggy (somente leitura)

Endpoints de validação (sem autenticação de usuário nesta etapa): `POST /pluggy/connect-token`, `GET /pluggy/items/{item_id}/accounts|transactions|investments` e `POST /pluggy/webhook`. Contrato em [specs/007-pluggy-integration/contracts/api.md](../specs/007-pluggy-integration/contracts/api.md).

Variáveis de ambiente (nunca em arquivo versionado):

| Variável | Obrigatória | Uso |
|---|---|---|
| `PLUGGY_CLIENT_ID` | sim | autenticação na Pluggy |
| `PLUGGY_CLIENT_SECRET` | sim | autenticação na Pluggy |
| `PLUGGY_BASE_URL` | não | padrão `https://api.pluggy.ai` |
| `PLUGGY_WEBHOOK_URL` | não | enviada em `options.webhookUrl` do connect token |
| `PLUGGY_WEBHOOK_SECRET` | não | se definida, o webhook exige o cabeçalho `X-Webhook-Secret` igual a ela |

Testes: `uv run pytest` (Pluggy simulada, sem rede) e `uv run pytest -m integration` (sandbox, exige as duas primeiras variáveis).
