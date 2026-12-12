# Especificação da feature: Spike de conexão SSE entre API e app

**Branch**: `factory/spec-1`

**Criada em**: 2026-12-12

**Status**: Rascunho

**Entrada**: Issue #1 "Spike: conexão SSE entre API e app". Validar o canal de tempo real (SSE) entre a API e o app antes do MVP: a API envia um evento de status periódico com o horário do servidor, e o app mostra numa tela simples se está conectado ou desconectado e o último horário recebido. Deve funcionar em iOS, Android e web, seguindo o design system e a constitution.

## Cenários de usuário e testes *(obrigatório)*

### História 1 - Ver o estado da conexão e o último horário recebido (Prioridade: P1)

Quem desenvolve ou avalia o Fine abre a tela de verificação do canal de tempo real e vê, sem nenhuma ação, se o app está conectado à API e qual foi o último horário do servidor recebido, atualizado a cada novo evento.

**Por que esta prioridade**: é o objetivo do spike. Sem isso não há como validar o canal antes do MVP, que depende dele para sincronização e alertas.

**Teste independente**: com a API no ar, abrir a tela e confirmar que aparece "conectado" e que o horário muda a cada intervalo de envio.

**Cenários de aceitação**:

1. **Dado** que a API está no ar, **quando** o usuário abre a tela, **então** o app mostra "conectado" em até 5 segundos e exibe o horário do servidor do primeiro evento.
2. **Dado** que a tela está conectada, **quando** chega um novo evento periódico, **então** o último horário exibido é atualizado para o horário do evento.
3. **Dado** que a tela está aberta, **quando** o usuário sai dela, **então** a conexão é encerrada e deixa de consumir a API.

---

### História 2 - Perceber queda e recuperação da conexão (Prioridade: P2)

Se a API ficar indisponível ou a rede cair, a tela passa a mostrar "desconectado", mantém o último horário recebido e volta a "conectado" sozinha quando a API retorna.

**Por que esta prioridade**: um canal de tempo real só é confiável se a queda for visível e a recuperação for automática. É o que o spike precisa provar além do caminho feliz.

**Teste independente**: com a tela conectada, derrubar a API, confirmar "desconectado", subir a API de novo e confirmar o retorno a "conectado" sem interação do usuário.

**Cenários de aceitação**:

1. **Dado** que a tela está conectada, **quando** a API deixa de responder ou a rede cai, **então** o app mostra "desconectado" e preserva o último horário recebido.
2. **Dado** que a tela está "desconectado", **quando** a API volta a ficar disponível, **então** o app reconecta sozinho, mostra "conectado" e volta a atualizar o horário.
3. **Dado** que a API está fora do ar na abertura da tela, **quando** a tela carrega, **então** ela mostra "desconectado" e sem horário, sem exibir erro técnico.

---

### História 3 - Mesmo comportamento em iOS, Android e web (Prioridade: P3)

A tela se comporta igual nas três plataformas, de modo que o resultado do spike vale para o MVP inteiro.

**Por que esta prioridade**: a validação só serve se cobrir todas as plataformas-alvo, mas depende das histórias anteriores estarem prontas.

**Teste independente**: executar os cenários das histórias 1 e 2 em iOS, Android e no navegador.

**Cenários de aceitação**:

1. **Dado** a tela em iOS, Android ou web, **quando** se repetem os cenários das histórias 1 e 2, **então** o comportamento observado é o mesmo nas três.

---

### Casos de borda

- Eventos atrasados ou fora de ordem: a tela mostra sempre o horário do evento mais recente recebido, nunca um anterior.
- Rede instável com quedas curtas e repetidas: ao voltar a rede, a reconexão ocorre sem ação do usuário.
- App em segundo plano e depois em primeiro plano: a tela volta a refletir o estado real da conexão em poucos segundos.
- Várias telas ou abas abertas ao mesmo tempo: cada uma mantém sua própria conexão sem interferir nas outras.
- Diferença entre o relógio do aparelho e o do servidor: o horário exibido é sempre o do servidor.

## Requisitos *(obrigatório)*

### Requisitos funcionais

- **RF-001**: A API MUST expor um canal de eventos em tempo real (SSE) ao qual o app se conecta e do qual recebe eventos de status.
- **RF-002**: A API MUST enviar um evento de status a cada 5 segundos enquanto houver conexão aberta, contendo o horário atual do servidor.
- **RF-003**: A API MUST enviar um primeiro evento de status logo após a conexão ser aberta, sem esperar o primeiro intervalo.
- **RF-004**: A API MUST parar de enviar eventos e liberar os recursos quando o cliente encerra a conexão.
- **RF-005**: O app MUST ter uma tela simples que mostra o estado da conexão ("conectado" ou "desconectado") e o último horário do servidor recebido.
- **RF-006**: O app MUST abrir a conexão ao entrar na tela e encerrá-la ao sair.
- **RF-007**: O app MUST mostrar "desconectado" quando a conexão cair ou não puder ser aberta, preservando o último horário recebido.
- **RF-008**: O app MUST tentar reconectar automaticamente após uma queda, sem ação do usuário, e voltar a "conectado" quando a conexão for restabelecida.
- **RF-009**: A tela MUST funcionar em iOS, Android e web com o mesmo comportamento.
- **RF-010**: A tela MUST seguir o design system do app (tokens de cor, tipografia, radius e spacing, por meio do módulo de tema) e não conter textos nem marca da Circle.
- **RF-011**: O evento de status MUST conter apenas o horário do servidor; o canal não transporta dados financeiros nem de usuário nesta fase.
- **RF-012**: O canal MUST ser somente leitura: o app apenas recebe eventos e nenhuma ação financeira ou alteração de dados é feita por ele.

### Entidades principais

- **Evento de status**: mensagem periódica enviada pela API, com o horário do servidor no momento do envio.
- **Estado da conexão**: situação do app em relação ao canal, "conectado" ou "desconectado", mais o último horário recebido (vazio até o primeiro evento).

## Critérios de sucesso *(obrigatório)*

### Resultados mensuráveis

- **CS-001**: Com a API no ar, a tela mostra "conectado" e o primeiro horário em até 5 segundos após a abertura, nas três plataformas.
- **CS-002**: Durante uma sessão estável de 10 minutos, o horário exibido é atualizado a cada 5 segundos (tolerância de 2 segundos) em 100% dos intervalos.
- **CS-003**: Após derrubar a API, a tela mostra "desconectado" em até 15 segundos.
- **CS-004**: Após a API voltar, a tela volta a "conectado" sozinha em até 30 segundos.
- **CS-005**: Os cenários de aceitação das histórias 1 e 2 passam em iOS, Android e web, e o resultado fica registrado para orientar a decisão sobre o canal no MVP.

## Premissas

- Esta é uma validação técnica (spike): a tela e o endpoint servem para provar o canal, não são funcionalidade final do MVP.
- O endpoint não exige autenticação nesta fase, pois só envia o horário do servidor, sem dados sensíveis. Autenticação do canal será tratada na feature que enviar dados do usuário.
- O intervalo de 5 segundos, dado como exemplo na issue, é adotado como definitivo para o spike.
- O horário é exibido no formato local do usuário, a partir do horário do servidor.
- Os textos da tela ficam em português.
- A tela é a tela inicial do app, sem integração à navegação final do MVP.
- A web e os apps nativos usam a mesma biblioteca de cliente SSE (`react-native-sse`), conforme a constitution; se ela não funcionar na web, isso é um achado do spike a ser registrado.
- Fora do escopo: push em segundo plano, eventos de negócio (sync, alertas), autenticação do canal e escalabilidade para muitos clientes.
