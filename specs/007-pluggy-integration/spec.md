# Especificação da Feature: Integração da API com a Pluggy (spike, sandbox, somente leitura)

**Branch**: `factory/spec-7`

**Criada em**: 2026-12-12

**Status**: Rascunho

**Entrada**: Issue #7 — "Spike: integração da API com a Pluggy (sandbox, somente leitura)".

## Cenários de Usuário e Testes *(obrigatório)*

### História 1 - Conectar-se à Pluggy com segurança (Prioridade: P1)

Como time do Fine, queremos que a API se identifique na Pluggy com as credenciais do ambiente e reaproveite a autorização obtida enquanto ela for válida, para validar a integração sem expor segredos nem autenticar a cada chamada.

**Por que esta prioridade**: Sem autenticação nenhuma outra leitura funciona.

**Teste independente**: Com a Pluggy simulada, duas operações seguidas disparam uma única autenticação; com o sandbox, a autenticação retorna uma autorização válida.

**Cenários de aceite**:

1. **Dado** credenciais definidas no ambiente, **Quando** a API precisa falar com a Pluggy, **Então** ela se autentica e usa a autorização obtida.
2. **Dado** uma autorização ainda válida, **Quando** ocorrem novas chamadas, **Então** a autorização é reaproveitada sem nova autenticação.
3. **Dado** uma autorização expirada, **Quando** ocorre nova chamada, **Então** a API se autentica de novo de forma transparente.
4. **Dado** credenciais ausentes ou rejeitadas, **Quando** a API tenta se autenticar, **Então** ela devolve um erro claro, sem revelar as credenciais.

---

### História 2 - Gerar token de conexão para o app (Prioridade: P1)

Como app do Fine, quero pedir à API um token de conexão para abrir o fluxo de consentimento da Pluggy (Pluggy Connect), para que o usuário conecte seu banco.

**Por que esta prioridade**: É o ponto de entrada para obter qualquer conexão (item).

**Teste independente**: Chamar o endpoint e receber um token de curta duração, sem credenciais da Pluggy na resposta.

**Cenários de aceite**:

1. **Dado** a API autenticada, **Quando** o app solicita um token de conexão, **Então** recebe um token utilizável no Pluggy Connect.
2. **Dado** falha da Pluggy, **Quando** o app solicita o token, **Então** recebe um erro padronizado, sem detalhes internos.

---

### História 3 - Ler contas, transações e investimentos de um item (Prioridade: P1)

Como time do Fine, quero informar o identificador de uma conexão (itemId) e obter contas, transações e investimentos no modelo próprio do Fine, para validar que os dados necessários ao MVP estão disponíveis.

**Por que esta prioridade**: É o objetivo central do spike: provar que os dados chegam e podem ser mapeados.

**Teste independente**: Com o item do conector "Pluggy Bank" no sandbox, as três leituras retornam dados no modelo do Fine, sem campos no formato cru da Pluggy.

**Cenários de aceite**:

1. **Dado** um itemId válido, **Quando** pedimos as contas, **Então** recebemos todas as contas no modelo do Fine.
2. **Dado** uma conta com mais transações do que cabem em uma página, **Quando** pedimos as transações, **Então** recebemos todas, percorrendo todas as páginas.
3. **Dado** um itemId válido, **Quando** pedimos os investimentos, **Então** recebemos os investimentos no modelo do Fine.
4. **Dado** um itemId inexistente ou sem permissão, **Quando** pedimos qualquer leitura, **Então** recebemos um erro padronizado (não encontrado), sem repassar a resposta crua da Pluggy.

---

### História 4 - Receber e registrar eventos de webhook (Prioridade: P2)

Como time do Fine, quero que a API receba os eventos de webhook da Pluggy (item criado, atualizado e com erro) e os registre, para confirmar que o canal de notificação funciona. Não há persistência nesta etapa.

**Por que esta prioridade**: Valida o canal de tempo real, mas o MVP pode começar só com leitura sob demanda.

**Teste independente**: Enviar um evento de cada tipo ao endpoint e verificar a resposta de sucesso e o registro do evento.

**Cenários de aceite**:

1. **Dado** um evento de item criado, atualizado ou com erro, **Quando** a Pluggy o envia, **Então** a API responde com sucesso e registra tipo do evento e itemId.
2. **Dado** um evento malformado, **Quando** chega ao endpoint, **Então** a API o rejeita; um evento bem formado de tipo desconhecido é aceito sem falhar.

---

### Casos de Borda

- Credenciais da Pluggy ausentes no uso.
- A Pluggy indisponível, lenta ou com limite de requisições excedido.
- Autorização que expira entre duas chamadas.
- Item em estado de erro, em atualização ou com consentimento expirado/revogado (tratado como estado, não como falha genérica — constitution III).
- Item sem investimentos ou sem transações (retorno vazio, não erro).
- Transações em múltiplas páginas e valores/datas em formatos diferentes dos do Fine.
- Webhook repetido (mesmo evento entregue mais de uma vez).

## Requisitos *(obrigatório)*

### Requisitos Funcionais

- **RF-001**: O sistema DEVE se autenticar na Pluggy usando credenciais lidas apenas de variáveis de ambiente (`PLUGGY_CLIENT_ID`, `PLUGGY_CLIENT_SECRET`).
- **RF-002**: O sistema DEVE reaproveitar a autorização da Pluggy enquanto válida e renová-la quando expirar.
- **RF-003**: O sistema DEVE expor um endpoint que gera um token de conexão para o app abrir o Pluggy Connect.
- **RF-004**: Dado um itemId, o sistema DEVE retornar as contas da conexão no modelo próprio do Fine.
- **RF-005**: Dado um itemId, o sistema DEVE retornar as transações no modelo próprio do Fine, percorrendo todas as páginas da Pluggy.
- **RF-006**: Dado um itemId, o sistema DEVE retornar os investimentos no modelo próprio do Fine.
- **RF-007**: O sistema NUNCA DEVE expor o formato cru da Pluggy nas respostas.
- **RF-008**: O sistema DEVE receber webhooks da Pluggy para item criado, atualizado e com erro, e registrar o evento (tipo e itemId), sem persistência.
- **RF-009**: O sistema NÃO DEVE executar nenhuma operação de escrita nem iniciação de pagamento na instituição do usuário (constitution I); só leitura.
- **RF-010**: O sistema NÃO DEVE gravar credenciais, autorizações ou tokens em logs, respostas de erro, repositório ou testes (constitution III).
- **RF-011**: Falhas da Pluggy (autenticação, item inexistente, indisponibilidade, limite de requisições) DEVEM virar erros padronizados do Fine.
- **RF-012**: A validação DEVE usar o conector "Pluggy Bank" do sandbox, com dados fictícios.
- **RF-013**: Os endpoints DEVEM ser cobertos por testes de comportamento com a Pluggy simulada (sem rede) e por testes de integração (`@pytest.mark.integration`) contra o sandbox, que só rodam com as credenciais definidas e cobrem autenticação, token de conexão e leitura de contas, transações e investimentos.

### Entidades-Chave

- **Conta**: conta ou cartão do usuário em uma instituição (identificador, tipo, nome, saldo, moeda).
- **Transação**: lançamento de uma conta (identificador, conta, data, descrição, valor, moeda, tipo).
- **Investimento**: posição do usuário (identificador, tipo, nome, valor, moeda).
- **Token de conexão**: credencial temporária entregue ao app para abrir o Pluggy Connect.
- **Evento de webhook**: notificação da Pluggy (tipo do evento, itemId).

## Critérios de Sucesso *(obrigatório)*

### Resultados Mensuráveis

- **CS-001**: 100% das leituras (contas, transações, investimentos) de um item do sandbox "Pluggy Bank" retornam no modelo do Fine, sem campos crus da Pluggy.
- **CS-002**: Em uma sequência de chamadas dentro da validade da autorização, ocorre apenas 1 autenticação na Pluggy.
- **CS-003**: Para uma conta com transações em várias páginas, 100% das transações são retornadas.
- **CS-004**: Os 3 tipos de evento de webhook são aceitos e registrados em 100% dos casos de teste.
- **CS-005**: Nenhuma credencial ou token aparece em logs, respostas ou arquivos versionados.
- **CS-006**: A suíte de testes sem rede passa por completo e a suíte de integração passa contra o sandbox com as credenciais definidas.

## Premissas

- Spike para validar a integração antes do MVP; o resultado é código de API pequeno e testado, não um produto final.
- Fora do escopo: banco de dados, telas do app e o widget Pluggy Connect (outra issue).
- Endpoints, autenticação e paginação serão confirmados na documentação oficial (https://docs.pluggy.ai) durante o plano.
- O sandbox da Pluggy e suas credenciais estão disponíveis na CI/ambiente de desenvolvimento.
- Autenticação de usuários do Fine na API não faz parte deste spike; os endpoints são de validação.
- A validação de origem/assinatura do webhook será avaliada no plano, conforme a documentação da Pluggy.
