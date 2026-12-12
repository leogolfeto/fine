# Validação por plataforma: Spike de conexão SSE

Cenários do [quickstart.md](./quickstart.md). O agente da fábrica não tem navegador, emulador nem aparelho, e o `curl` contra a API local exigiu aprovação que não estava disponível; por isso só os testes automatizados e o gate foram executados.

## Verificado pelo agente

| Verificação | Resultado |
|---|---|
| `pytest` da API (`/events/status`: 200 + `text/event-stream`, primeiro evento imediato em UTC, eventos periódicos, desconexão do cliente, CORS só `GET`) | passou, cobertura 100% |
| `ruff`, `ruff format`, `pyright` strict na API | passou |
| `bandit` e `pip-audit` na API | sem achados |
| `npm run check` (ESLint e `tsc`) no app | passou |
| `curl -N` em `/events/status` com a API no ar | **não executado** (comando não aprovado no ambiente) |

## Cenários (CS-005)

| # | Cenário | Web | iOS | Android |
|---|---|---|---|---|
| 1 | Abrir a tela com a API no ar: "conectado" e horário em até 5 s | pendente de validação humana | pendente de validação humana | pendente de validação humana |
| 2 | 10 min: horário a cada 5 s (±2 s) | pendente | pendente | pendente |
| 3 | Derrubar a API: "desconectado" em até 15 s, horário preservado | pendente | pendente | pendente |
| 4 | Subir a API: "conectado" em até 30 s | pendente | pendente | pendente |
| 5 | API fora do ar ao abrir: "desconectado", sem horário | pendente | pendente | pendente |
| 6 | Sair da tela: API deixa de enviar | pendente | pendente | pendente |

## Achados da implementação

- **Reconexão (RF-008)**: lendo `react-native-sse` 1.2.1, a biblioteca só repete a conexão quando o servidor fecha a resposta ou responde com status de erro; em falha de rede (API fora do ar, status 0) não reabre. Por isso `src/services/StatusStream.ts` reabre a conexão com espera fixa de 5 s após erro, fechamento ou 15 s sem eventos, e desliga o polling da biblioteca (`pollingInterval: 0`) para não haver conexões duplicadas. Reconexão esperada em até ~5 s após a API voltar (CS-004: 30 s).
- **Segundo plano**: ao voltar para primeiro plano com a tela `desconectado`, o hook reabre a conexão imediatamente.
- **Web**: comportamento do `XMLHttpRequest` com SSE na web ainda precisa ser confirmado por humano; CORS está liberado para `http://localhost:8081` (confirmar a porta do `expo start --web`).
