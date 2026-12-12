# Contrato: canal de eventos de status

## Endpoint

`GET /events/status`

- Sem autenticação e sem parâmetros nesta fase.
- Resposta `200` com `Content-Type: text/event-stream`, conexão mantida aberta.
- Somente leitura: não há corpo de requisição nem efeito colateral na API.

## Eventos

Evento nomeado `status`, enviado imediatamente após a abertura e depois a cada 5 segundos:

```text
event: status
data: {"server_time": "2026-12-12T15:04:05.123456Z"}

```

| Campo | Tipo | Descrição |
|---|---|---|
| `server_time` | string ISO 8601 (UTC) | Horário do servidor no momento do envio |

O evento não carrega nenhum outro dado (RF-011).

## Keep-alive

Quando ocioso, o servidor pode enviar comentários SSE (`: ping`). O cliente os ignora.

## Encerramento

O cliente encerra fechando a conexão. O servidor deixa de gerar eventos para ela (RF-004).

## CORS

Origens permitidas por configuração (padrão: `http://localhost:8081`), método `GET`.

## Comportamento esperado do cliente

- Considera "conectado" ao abrir a conexão ou receber evento.
- Considera "desconectado" em erro, fechamento ou mais de 15 s sem eventos.
- Reconecta automaticamente; exibe sempre o `server_time` mais recente recebido.
