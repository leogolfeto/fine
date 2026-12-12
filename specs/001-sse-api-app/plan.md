# Plano de implementação: Spike de conexão SSE entre API e app

**Branch**: `factory/spec-1` | **Data**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

## Resumo

A API expõe `GET /events/status`, um endpoint SSE que envia o horário do servidor logo na abertura e depois a cada 5 segundos. O app tem uma tela única que abre a conexão com `react-native-sse`, mostra "conectado" ou "desconectado" e o último horário recebido, reconecta sozinha após queda e fecha a conexão ao sair. A tela usa um módulo de tema gerado a partir dos tokens do design system. O objetivo é validar o canal em iOS, Android e web antes do MVP.

## Contexto técnico

**Linguagem/Versão**: Python 3.12 (API); TypeScript strict, Expo SDK 58 / React Native 0.88 (app)

**Dependências principais**: FastAPI (suporte nativo a SSE via `fastapi.sse`, já instalado), Pydantic; no app, `react-native-sse` (exigida pela constitution), `expo-font` e `@expo-google-fonts/nunito` (fonte do design system)

**Armazenamento**: N/A (sem persistência)

**Testes**: pytest com `TestClient` (API); no app, o gate é ESLint + `tsc`, e a validação funcional é manual (ver [quickstart.md](./quickstart.md))

**Plataforma-alvo**: API em Linux; app em iOS, Android e web (Expo)

**Tipo de projeto**: monorepo com web-service (`api/`) e mobile-app (`app/`)

**Metas de desempenho**: primeiro evento em até 5 s; intervalo de 5 s (tolerância de 2 s); detecção de queda em até 15 s; reconexão em até 30 s (CS-001 a CS-004)

**Restrições**: sem autenticação nesta fase e sem dados de usuário no evento; somente leitura; limites de 350 linhas por arquivo, 30 por função e complexidade 4

**Escala/Escopo**: um endpoint, uma tela, poucos clientes simultâneos (spike)

## Constitution Check

| Princípio | Avaliação |
|---|---|
| I. Somente leitura | Passa. O app só recebe eventos; a API não altera nada. |
| II. Sem recomendação de ativos | Não se aplica. |
| III. Segurança e privacidade | Passa. O evento só tem o horário do servidor; nenhum dado financeiro, credencial ou identificador trafega. Autenticação fica para a feature que enviar dados do usuário. |
| IV. KISS e DRY | Passa. Sem broker, sem estado global, sem router no app: a tela é a raiz do app no spike. |
| V. Casos de uso + MVC | Passa. Controller em `controllers/`, caso de uso em `use_cases/`, entidade em `models/`, formato do evento em `views/`. |
| VI. Limites de tamanho | Passa. Unidades pequenas por arquivo; o desenho cabe nos limites. |
| VII. Testes de comportamento | Passa. Testes via HTTP (`TestClient`) sobre o endpoint; sem mock de colaborador próprio. |
| VIII. Design system | Passa. Tela só usa o módulo de tema (tokens do `circle.design.md`), fonte Nunito, sem marca da Circle. |
| Dependências novas | `react-native-sse` (constitution), `expo-font` e `@expo-google-fonts/nunito` (Nunito). Justificativas em [research.md](./research.md). Na API não entra dependência nova, então `pip-audit` não muda. |

Reavaliação pós-design: sem violações; a tabela de complexidade não é necessária.

## Estrutura do projeto

### Documentação (esta feature)

```text
specs/001-sse-api-app/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── status-events.md
├── tasks.md             # gerado por /speckit-tasks
└── validation.md        # resultado da validação por plataforma (implement)
```

### Código-fonte

```text
api/
├── src/fine_api/
│   ├── app.py                         # registra o router e o CORS
│   ├── controllers/status_events.py   # GET /events/status (SSE)
│   ├── use_cases/stream_server_time.py# gera o horário do servidor a cada intervalo
│   ├── models/server_time.py          # entidade ServerTime
│   └── views/status_event.py          # formato do evento SSE
└── tests/test_status_events.py

app/
├── App.tsx                            # renderiza a tela de status
├── src/
│   ├── theme/                         # tokens (cores, tipografia, radius, spacing)
│   ├── screens/ConnectionStatusScreen.tsx
│   ├── hooks/useServerTimeStream.ts   # conexão SSE, estado e reconexão
│   └── config/apiUrl.ts               # URL da API (EXPO_PUBLIC_API_URL)
```

**Decisão de estrutura**: Option 3 (mobile + API). A tela fica como raiz do app porque o spike não tem navegação; o Expo Router entra quando existir mais de uma tela.

## Rastreabilidade

| Requisito | Onde é atendido |
|---|---|
| RF-001 a RF-004 | `controllers/status_events.py`, `use_cases/stream_server_time.py` |
| RF-005 a RF-008 | `hooks/useServerTimeStream.ts`, `screens/ConnectionStatusScreen.tsx` |
| RF-009 | `react-native-sse` em todas as plataformas; validação em [quickstart.md](./quickstart.md) |
| RF-010 | `src/theme/` e a tela |
| RF-011, RF-012 | [contrato](./contracts/status-events.md) |
