# Modelo de dados: Spike de conexão SSE entre API e app

Sem persistência. As duas entidades existem apenas em memória.

## ServerTime (API, `models/server_time.py`)

Horário do servidor num instante.

| Campo | Tipo | Regra |
|---|---|---|
| `server_time` | datetime com fuso | Sempre em UTC; gerado no momento do envio |

## Evento de status (API, `views/status_event.py`)

Formato enviado no canal. Ver [contrato](./contracts/status-events.md).

| Campo | Tipo | Regra |
|---|---|---|
| `server_time` | string ISO 8601 em UTC | Vem de `ServerTime`; é o único dado do evento |

## Estado da conexão (app, `hooks/useServerTimeStream.ts`)

| Campo | Tipo | Regra |
|---|---|---|
| `status` | `'connected' \| 'disconnected'` | Inicial: `disconnected` |
| `lastServerTime` | `Date \| null` | Inicial: `null`; só é atualizado com um horário mais recente que o atual; preservado em queda |

### Transições

```text
disconnected --(conexão aberta ou evento recebido)--> connected
connected    --(erro, fechamento ou 15 s sem evento)--> disconnected
disconnected --(reconexão automática bem-sucedida)--> connected
```

Ao sair da tela, a conexão é fechada e o estado é descartado.
