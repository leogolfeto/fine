# Pesquisa: Spike de conexão SSE entre API e app

Não havia marcadores `NEEDS CLARIFICATION`. As decisões abaixo fecham escolhas técnicas. Itens marcados como **a confirmar** dependem de comportamento de biblioteca que não foi verificado nesta etapa e viram tarefa de verificação no spike.

## 1. SSE no servidor

- **Decisão**: usar o suporte nativo do FastAPI (`fastapi.sse.EventSourceResponse` com um gerador assíncrono), presente na versão já instalada (`fastapi>=0.168`).
- **Justificativa**: sem dependência nova; o FastAPI já envia `: ping` de keep-alive quando o gerador fica ocioso.
- **Alternativas**: `sse-starlette` (dependência extra sem ganho aqui); `StreamingResponse` manual (reimplementa o formato SSE).
- **A confirmar**: a assinatura exata (`ServerSentEvent`, retorno do gerador) na implementação, lendo `fastapi/sse.py`.

## 2. Intervalo e primeiro evento

- **Decisão**: o caso de uso emite o horário imediatamente e depois a cada 5 s. O intervalo é parâmetro do caso de uso, com padrão de 5 s, para os testes rodarem com intervalo curto sem mock.
- **Justificativa**: RF-002 e RF-003; testes de comportamento rápidos.

## 3. Cliente SSE no app

- **Decisão**: `react-native-sse` (imposta pela constitution), em um hook `useServerTimeStream`. O hook abre a conexão ao montar e chama `close()` ao desmontar.
- **Justificativa**: RF-006; isola a biblioteca em um único ponto.
- **A confirmar**: (a) reconexão automática embutida da biblioteca após erro (parâmetro de intervalo de polling) e se ela atende a RF-008 e CS-004; caso contrário, o hook reabre a conexão com espera fixa; (b) funcionamento na web, já que a biblioteca se apoia em `XMLHttpRequest`; se falhar, o resultado é um achado do spike (premissa da spec); (c) versão compatível com Expo SDK 58, instalada com `npx expo install`.

## 4. Estado "conectado" e "desconectado"

- **Decisão**: "conectado" ao receber o evento de abertura da conexão ou o primeiro evento; "desconectado" no erro ou no fechamento, preservando o último horário.
- **Justificativa**: RF-007 e RF-008. Com a conexão aberta, a ausência de eventos por mais de 15 s também conta como queda (CS-003), pois conexões podem morrer sem erro explícito; o hook mantém um temporizador de inatividade renovado a cada evento.
- **Alternativa rejeitada**: só confiar nos eventos de erro da biblioteca, que não detectam conexão "meio aberta".

## 5. Web e CORS

- **Decisão**: `CORSMiddleware` na API liberando apenas as origens de desenvolvimento do Expo web (`http://localhost:8081`), configuráveis pela variável de ambiente `FINE_CORS_ORIGINS` (lista separada por vírgula); método `GET`.
- **Justificativa**: o navegador bloqueia a conexão SSE entre origens diferentes sem CORS (RF-009).
- **A confirmar**: porta usada pelo `expo start --web` na versão do projeto.

## 6. URL da API no app

- **Decisão**: `EXPO_PUBLIC_API_URL`, com padrão `http://localhost:8000`. Em Android emulador, usar `http://10.0.2.2:8000`; em aparelho físico, o IP da máquina na rede (documentado no quickstart).
- **Justificativa**: `localhost` não alcança a máquina de desenvolvimento a partir de emulador ou aparelho. Nenhum segredo está envolvido.

## 7. Tema e fonte

- **Decisão**: módulo `src/theme/` com os tokens usados pela tela (cores, tipografia, radius, spacing) copiados do `circle.design.md`; fonte Nunito via `@expo-google-fonts/nunito` e `expo-font`, com a tela aguardando o carregamento. Peso máximo 500 em títulos; sem modo escuro; estado "conectado" com `gumdrop-blue` (estado ativo) e "desconectado" com `ink-muted`, sem cor de alerta nova.
- **Justificativa**: constitution VIII; só os tokens necessários entram (KISS).
- **Dependências**: `expo-font` é o módulo recomendado pelo Expo para fontes; `@expo-google-fonts/nunito` distribui a Nunito. **A confirmar** com `npx expo install` as versões compatíveis com o SDK 58.

## 8. Navegação

- **Decisão**: sem Expo Router neste spike; `App.tsx` renderiza a tela.
- **Justificativa**: uma única tela; abstração só quando houver uso real (princípio IV).

## 9. Testes

- **API**: pytest com `TestClient`, lendo o fluxo `GET /events/status` com intervalo curto e verificando o cabeçalho `text/event-stream`, o primeiro evento imediato e o formato do payload. O teste de encerramento pelo cliente avalia que a leitura pode ser interrompida sem erro.
- **App**: sem framework de teste configurado no projeto; o gate é ESLint e `tsc`. A verificação dos cenários de aceitação é manual nas três plataformas, registrada no quickstart. Adicionar framework de testes no app está fora do escopo do spike.
