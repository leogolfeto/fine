# Plano de Implementação: Integração da API com a Pluggy (spike, sandbox, somente leitura)

**Branch**: `factory/spec-7` | **Data**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

## Resumo

A API ganha um cliente HTTP da Pluggy (autenticação com cache da apiKey, connect token, leitura de contas, transações e investimentos), mapeado para modelos próprios do Fine, mais um endpoint de webhook que só registra o evento. Segue casos de uso + MVC. Pesquisa em [research.md](./research.md).

## Contexto Técnico

**Linguagem/Versão**: Python 3.12

**Dependências Principais**: FastAPI, Pydantic (já existentes). Cliente HTTP: `httpx`, justificado abaixo.

**Armazenamento**: N/A (sem persistência neste spike)

**Testes**: pytest; Pluggy simulada com `httpx.MockTransport` (sem rede); integração com `@pytest.mark.integration` contra o sandbox

**Plataforma Alvo**: servidor Linux

**Tipo de Projeto**: web-service (`api/`)

**Metas de Desempenho**: N/A (spike)

**Restrições**: somente leitura; credenciais só em variável de ambiente; respostas da Pluggy em 10 s para o webhook (retornar 2xx rápido); limites da constitution (arquivo ≤ 350, função ≤ 30, complexidade ≤ 4)

**Escala/Escopo**: 5 endpoints, 1 item do sandbox "Pluggy Bank"

**Dependência nova**: `httpx` entra como dependência de runtime (hoje só há `httpx2` em dev, usado pelo TestClient). Justificativa: cliente HTTP assíncrono padrão para FastAPI, com `MockTransport` para testes sem rede. Precisa passar no `pip-audit`. A tarefa inicial confirma o nome do pacote já resolvido no `uv.lock` para evitar duplicidade com `httpx2`.

## Constitution Check

| Princípio | Avaliação |
|---|---|
| I. Somente leitura | OK. Só `POST /auth` e `POST /connect_token` (que não alteram nada no banco do usuário) e `GET` de dados. Nenhum endpoint de pagamento. |
| II. Sem recomendação de ativos | OK. Só devolve dados. |
| III. Segurança e privacidade | OK. Credenciais só do ambiente; apiKey só em memória; nada disso em log/erro/teste. Webhook registra apenas tipo e itemId. Consentimento expirado vira erro tipado (`409`), não falha genérica. |
| IV. KISS e DRY | OK. Um cliente HTTP, um mapeamento por entidade, sem abstração de provedor. |
| V. Casos de uso + MVC | OK. Controllers finos, um caso de uso por arquivo, views com os formatos de resposta. |
| VI. Limites | OK. Arquivos pequenos por responsabilidade; paginação em função própria para manter complexidade ≤ 4. |
| VII. Testes de comportamento | OK. Testes via HTTP com `MockTransport` na borda (a Pluggy é externa, não colaborador próprio). |
| VIII. Design system | N/A (sem UI). |

Reavaliado após o desenho (Fase 1): sem violações. Tabela de complexidade vazia.

## Estrutura do Projeto

### Documentação (esta feature)

```text
specs/007-pluggy-integration/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── api.md
└── tasks.md   # gerado por /speckit-tasks
```

### Código-fonte (raiz do repositório)

```text
api/
├── src/fine_api/
│   ├── controllers/
│   │   ├── pluggy_connect.py        # POST /pluggy/connect-token
│   │   ├── pluggy_items.py          # GET /pluggy/items/{item_id}/accounts|transactions|investments
│   │   └── pluggy_webhook.py        # POST /pluggy/webhook
│   ├── use_cases/
│   │   ├── create_connect_token.py
│   │   ├── list_accounts.py
│   │   ├── list_transactions.py
│   │   ├── list_investments.py
│   │   └── register_pluggy_event.py
│   ├── models/
│   │   ├── account.py  transaction.py  investment.py
│   │   ├── connect_token.py  pluggy_event.py
│   │   └── pluggy_client.py         # cliente HTTP, cache da apiKey, paginação, erros
│   └── views/
│       ├── pluggy.py                # respostas e erros padronizados
│       └── ...
└── tests/
    ├── test_pluggy_connect.py  test_pluggy_items.py  test_pluggy_webhook.py
    └── test_pluggy_integration.py   # @pytest.mark.integration
```

**Decisão de estrutura**: segue as camadas da constitution dentro de `api/`; o cliente da Pluggy fica em `models/` (repositório de dados externo), conforme a tabela de camadas.

## Rastreamento de Complexidade

Sem violações a justificar.
