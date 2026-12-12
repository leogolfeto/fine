# Quickstart: validar o canal SSE

Contrato em [contracts/status-events.md](./contracts/status-events.md); estados em [data-model.md](./data-model.md).

## Pré-requisitos

- `uv` e Node instalados; dependências instaladas (`uv sync` em `api/`, `npm install` em `app/`).
- Para Android emulador: `EXPO_PUBLIC_API_URL=http://10.0.2.2:8000`. Para aparelho físico: o IP da máquina na rede, com a API ouvindo em `0.0.0.0`.

## 1. API

```bash
cd api
uv run pytest                      # testes do endpoint e cobertura
uv run fine-api                    # sobe em http://127.0.0.1:8000
curl -N http://127.0.0.1:8000/events/status
```

**Esperado**: um evento `status` imediato e outro a cada 5 s, com `server_time` em UTC.

## 2. App

```bash
cd app
npm run check                      # ESLint e tsc
npm run web                        # ou npm run ios / npm run android
```

## 3. Cenários de validação (repetir em iOS, Android e web)

| # | Passo | Esperado |
|---|---|---|
| 1 | Com a API no ar, abrir a tela | "conectado" e horário em até 5 s (CS-001) |
| 2 | Observar por 10 minutos | horário atualiza a cada 5 s, tolerância de 2 s (CS-002) |
| 3 | Derrubar a API | "desconectado" em até 15 s, horário preservado (CS-003) |
| 4 | Subir a API de novo | "conectado" sozinho em até 30 s (CS-004) |
| 5 | Abrir a tela com a API fora do ar | "desconectado", sem horário, sem erro técnico |
| 6 | Sair da tela | a API deixa de enviar para esse cliente (RF-004, RF-006) |

Registrar o resultado por plataforma (CS-005), incluindo qualquer limitação encontrada na web ou na reconexão.
