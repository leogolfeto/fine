---

description: "Tarefas do spike de conexão SSE entre API e app"
---

# Tarefas: Spike de conexão SSE entre API e app

**Entrada**: documentos de `specs/001-sse-api-app/` (plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md)

**Testes**: incluídos para a API, porque a constitution exige testes de comportamento e cobertura ≥ 85%. No app o gate é ESLint e `tsc`; a validação funcional é manual (quickstart).

**Limites (constitution VI)**: arquivo ≤ 350 linhas, função ≤ 30 linhas, complexidade ≤ 4. Sem `# noqa`, `# type: ignore` ou `eslint-disable`.

## Formato: `[ID] [P?] [História] Descrição`

- **[P]**: pode rodar em paralelo (arquivos diferentes, sem dependência)
- **[US1..US3]**: história de usuário da spec

## Fase 1: Setup

- [ ] T001 Ler `api/.venv/lib/python3.12/site-packages/fastapi/sse.py` e confirmar a assinatura de `EventSourceResponse` e `ServerSentEvent` antes de implementar (research.md, item 1)
- [ ] T002 [P] Instalar no app, com `npx expo install` em `app/`, `react-native-sse`, `expo-font` e `@expo-google-fonts/nunito`, atualizando `app/package.json` e `app/package-lock.json` (research.md, itens 3 e 7)
- [ ] T003 [P] Criar `app/src/config/apiUrl.ts` exportando a URL base da API a partir de `EXPO_PUBLIC_API_URL`, com padrão `http://localhost:8000` (research.md, item 6)

## Fase 2: Fundação (bloqueia as histórias)

- [ ] T004 Criar o módulo de tema em `app/src/theme/` (`colors.ts`, `typography.ts`, `radius.ts`, `spacing.ts`, `index.ts`) com só os tokens usados pela tela, copiados de `docs/design-system/circle.design.md`, com Nunito no lugar da Circularxx e peso máximo 500 em títulos
- [ ] T005 [P] Criar `api/src/fine_api/models/server_time.py` com a entidade `ServerTime` conforme `data-model.md` (`ServerTime.server_time`, datetime com fuso em UTC)
- [ ] T006 [P] Criar `api/src/fine_api/views/status_event.py` com o formato do evento `status` conforme `contracts/status-events.md` e `data-model.md` (`Evento de status.server_time`, ISO 8601 em UTC), construído a partir de `ServerTime`

## Fase 3: História 1 - Ver o estado da conexão e o último horário (P1) 🎯 MVP

**Objetivo**: a tela mostra "conectado" e o horário do servidor, atualizado a cada evento, e fecha a conexão ao sair.

**Teste independente**: cenários 1, 2 e 6 do [quickstart.md](./quickstart.md).

### Testes da API

- [ ] T007 [P] [US1] Criar `api/tests/test_status_events.py` com testes via `TestClient` em `GET /events/status`: resposta `200` com `text/event-stream`; primeiro evento `status` imediato com `server_time` ISO em UTC; segundo evento depois do intervalo curto configurado; leitura interrompida pelo cliente sem erro (RF-001 a RF-004)

### Implementação da API

- [ ] T008 [US1] Criar `api/src/fine_api/use_cases/stream_server_time.py` com gerador assíncrono que emite `ServerTime` imediatamente e depois a cada intervalo (padrão 5 s, parâmetro `interval_seconds`), sem conhecer HTTP (RF-002, RF-003)
- [ ] T009 [US1] Criar `api/src/fine_api/controllers/status_events.py` com `GET /events/status` retornando `EventSourceResponse` a partir do caso de uso e da view (RF-001, RF-004)
- [ ] T010 [US1] Registrar o router em `api/src/fine_api/app.py` e adicionar `CORSMiddleware` somente para `GET`, com origens vindas da variável de ambiente `FINE_CORS_ORIGINS` (lista separada por vírgula, padrão `http://localhost:8081`) (research.md, item 5)

### Implementação do app

- [ ] T011 [US1] Criar `app/src/hooks/useServerTimeStream.ts`: abre a conexão com `react-native-sse` em `${API_URL}/events/status` ao montar, trata o evento `status`, atualiza `lastServerTime` só se o horário for mais recente (`Estado da conexão.lastServerTime`, `data-model.md`), marca `status` como `connected` (`Estado da conexão.status`, `data-model.md`) e chama `close()` ao desmontar (RF-006)
- [ ] T012 [US1] Criar `app/src/screens/ConnectionStatusScreen.tsx` com o estado da conexão e o último horário no formato local, usando só o tema; carrega a Nunito antes de renderizar (RF-005, RF-010)
- [ ] T013 [US1] Substituir o conteúdo de `app/App.tsx` para renderizar `ConnectionStatusScreen`

**Checkpoint**: com a API no ar, a tela mostra "conectado" e o horário muda a cada 5 s.

## Fase 4: História 2 - Queda e recuperação (P2)

**Objetivo**: "desconectado" em queda, com último horário preservado, e reconexão automática.

**Teste independente**: cenários 3, 4 e 5 do quickstart.

- [ ] T014 [US2] Em `app/src/hooks/useServerTimeStream.ts`, marcar `disconnected` nos eventos de erro e fechamento, preservando `lastServerTime`; estado inicial `disconnected` e `null` (RF-007)
- [ ] T015 [US2] No mesmo hook, adicionar temporizador de inatividade de 15 s renovado a cada evento, que marca `disconnected` quando expira (research.md, item 4; CS-003)
- [ ] T016 [US2] No mesmo hook, garantir a reconexão automática: verificar se o intervalo de reconexão da `react-native-sse` atende CS-004; se não, reabrir a conexão com espera fixa após erro ou inatividade (RF-008)
- [ ] T017 [US2] Em `app/src/screens/ConnectionStatusScreen.tsx`, exibir "desconectado" sem horário e sem mensagem de erro técnica quando nunca houve evento (cenário 5)

**Checkpoint**: derrubar e subir a API alterna a tela entre "desconectado" e "conectado" sem ação do usuário.

## Fase 5: História 3 - Mesmo comportamento em iOS, Android e web (P3)

**Objetivo**: validar e registrar o resultado nas três plataformas.

**Teste independente**: quickstart completo em cada plataforma.

- [ ] T018 [US3] Criar `specs/001-sse-api-app/validation.md` com a tabela de cenários do quickstart (web, iOS, Android) e o resultado de cada um. O agente só preenche o que conseguir executar (web, `curl`); iOS e Android ficam como "pendente de validação humana" (RF-009, CS-005)
- [ ] T019 [US3] Se a validação apontar ajuste necessário (URL de emulador Android, porta de CORS, comportamento na web), aplicá-lo nos arquivos afetados e atualizar `quickstart.md`
- [ ] T023 [US3] Em `app/src/hooks/useServerTimeStream.ts`, ao voltar para primeiro plano (`AppState`), reabrir a conexão se estiver `disconnected` (caso de borda de segundo plano da spec)

## Fase 6: Acabamento

- [ ] T020 [P] Rodar o gate da API em `api/`: `uv run ruff check`, `uv run ruff format --check`, `uv run pyright` e `uv run pytest` (cobertura ≥ 85%)
- [ ] T021 [P] Rodar `npm run check` em `app/` (ESLint e `tsc`)
- [ ] T022 Rodar `scripts/check_limits.py` e `uv run pip-audit` e `uv run bandit` em `api/`; corrigir qualquer achado sem afrouxar regra

## Dependências e ordem de execução

- Fase 1 antes de tudo; T002 e T003 independem de T001.
- Fase 2 bloqueia as histórias. T005 e T006 em paralelo; T004 independe das duas.
- US1 depende da Fase 2. Dentro da US1: T008 antes de T009; T009 antes de T010; T011 antes de T012 e T013. A API (T007 a T010) e o app (T011 a T013) podem andar em paralelo.
- US2 depende de US1 (edita os mesmos arquivos do app), em sequência T014 a T017.
- US3 depende de US1 e US2.
- Acabamento por último.

## Exemplo de paralelismo

```text
Após a Fase 2:  T007 + T008 (API)  ||  T011 (app)
Setup:          T002 || T003
Acabamento:     T020 || T021
```

## Estratégia de implementação

1. MVP: Fases 1, 2 e 3 (conexão e horário nas telas, caminho feliz).
2. Acrescentar a US2 (queda e reconexão), que é o que mais valida o canal.
3. Fechar com a validação multiplataforma (US3) e o registro do resultado.
