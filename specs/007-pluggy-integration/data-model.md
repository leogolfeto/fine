# Modelo de Dados

Modelos Pydantic do Fine. Nada é persistido. Nenhum campo cru da Pluggy é exposto (RF-007). Valores monetários como `Decimal` serializado em string, na moeda do campo `currency`.

## Conta (`Account`)

| Campo | Tipo | Origem na Pluggy |
|---|---|---|
| `id` | str | `id` |
| `kind` | `bank` \| `credit` | `type` |
| `name` | str | `marketingName` ou `name` |
| `balance` | Decimal | `balance` |
| `currency` | str | `currencyCode` |

## Transação (`Transaction`)

| Campo | Tipo | Origem |
|---|---|---|
| `id` | str | `id` |
| `account_id` | str | `accountId` |
| `date` | date | `date` |
| `description` | str | `description` |
| `amount` | Decimal | `amount` (positivo; o sinal vem de `direction`) |
| `currency` | str | `currencyCode` |
| `direction` | `credit` \| `debit` | `type` |

## Investimento (`Investment`)

| Campo | Tipo | Origem |
|---|---|---|
| `id` | str | `id` |
| `kind` | `fixed_income` \| `equity` \| `etf` \| `mutual_fund` \| `coe` \| `security` \| `other` | `type` |
| `name` | str | `name` |
| `value` | Decimal | `balance` |
| `currency` | str | `currencyCode` |

## Token de conexão (`ConnectToken`)

| Campo | Tipo |
|---|---|
| `access_token` | str (30 min de validade; nunca logado) |

## Evento de webhook (`PluggyEvent`)

| Campo | Tipo | Regra |
|---|---|---|
| `event` | str | obrigatório; tipos conhecidos: `item/created`, `item/updated`, `item/error` |
| `event_id` | str | obrigatório |
| `item_id` | str \| None | presente em `item/*` |

Corpo sem `event` ou `eventId` é inválido (`400`).

## Erro (`ApiError`)

`error` (código estável) e `message` (português). Ver tabela em [research.md](./research.md#5-erros-padronizados).

## Estado interno

`PluggyClient` guarda a `apiKey` e o instante de expiração em memória; transições: sem chave → válida → expirada → renovada.
