# Constitution do Fine

O Fine é um assistente de finanças pessoais por chat: lê contas, cartões e investimentos via Open Finance (agregador Pluggy) e responde a perguntas em linguagem natural com Claude. Esta constitution vale para toda spec, plano, tarefa e linha de código do monorepo.

## Princípios

### I. Somente leitura (NÃO NEGOCIÁVEL)

O Fine nunca movimenta dinheiro nem altera nada na instituição financeira do usuário.

- O consentimento no Open Finance pede só escopos de leitura de dados; iniciação de pagamento (Pix e afins) está fora do escopo.
- Nenhuma tool do LLM altera estado fora do banco de dados do próprio Fine.
- Escrita só no PostgreSQL do Fine: sync, categorias, correções do usuário e insights.

**Motivo:** elimina o risco de o modelo ou um bug executar uma ação financeira.

### II. Informar e analisar, nunca recomendar ativos (NÃO NEGOCIÁVEL)

O Fine descreve e analisa os dados do usuário (por exemplo, "sua carteira está 70% em renda variável"), mas não recomenda comprar, vender ou manter ativos específicos.

- O system prompt e os evals do chat cobrem essa regra.

**Motivo:** recomendação personalizada de investimento é atividade regulada pela CVM.

### III. Segurança e privacidade dos dados financeiros

- O usuário dá o consentimento no Pluggy Connect; o Fine nunca vê nem guarda senha bancária.
- Credenciais da Pluggy (clientId/secret) ficam só no backend, em variável de ambiente; nunca no app, no repositório ou em logs.
- Tokens e identificadores de conexão são criptografados em repouso.
- O LLM recebe agregados e só os lançamentos necessários para a pergunta, nunca o extrato bruto completo.
- Detecção de anomalias é código determinístico; o LLM só redige o alerta.
- Desenvolvimento começa no sandbox da Pluggy com dados fictícios.
- Consentimento expirado ou revogado é um estado tratado no app, não um erro.

### IV. Simplicidade: KISS e DRY

- A solução mais simples que atende à spec vence; abstração nova precisa de um uso real, não de um uso futuro.
- Regra de negócio existe em um só lugar.
- Nomes de funções, classes e arquivos são descritivos e coesos: o nome diz o que a unidade faz, e ela faz só isso.

### V. Casos de uso + MVC

A API segue camadas fixas:

| Camada | Pasta | Papel |
|---|---|---|
| Controller | `api/src/fine_api/controllers/` | Rotas FastAPI; validam a entrada e chamam um caso de uso |
| Caso de uso | `api/src/fine_api/use_cases/` | Uma regra de negócio por arquivo |
| Model | `api/src/fine_api/models/` | Entidades Pydantic e repositórios |
| View | `api/src/fine_api/views/` | Formato das respostas HTTP e dos eventos SSE |

Controllers não contêm regra de negócio; casos de uso não conhecem HTTP. A rota `/health` é a referência.

### VI. Limites de tamanho e complexidade (NÃO NEGOCIÁVEL)

Valem para Python e TypeScript e são bloqueados pelo quality gate:

- **Arquivo:** alvo de 300 linhas; acima de 350, o merge é bloqueado. A divisão é por responsabilidade, nunca por contagem.
- **Função:** de 20 a 30 linhas; acima de 30, bloqueado.
- **Complexidade ciclomática:** no máximo 4 por função.

Esses limites não entram na tabela de violações justificadas do plano: o desenho precisa caber neles.

### VII. Testes de comportamento

- Testes exercitam a interface pública (requisição HTTP, chamada do caso de uso) e verificam a saída. Não testam detalhes de implementação, como chamadas internas, mocks de colaboradores próprios ou estrutura de classes.
- Cobertura mínima de 85% na API, verificada pelo quality gate.
- Todo bug corrigido ganha um teste que reproduz o comportamento errado.

### VIII. Design system do app

- Toda UI do app usa os tokens de `docs/design-system/circle.design.md` (cores, tipografia, radius, spacing e componentes), por meio de um módulo de tema; nada de valores visuais soltos.
- A fonte é Nunito (a Circularxx é licenciada).
- Só a linguagem visual é usada: nada de marca, logo, nomes de produto ou textos da Circle.
- Telas pequenas reduzem a escala de display, mantendo a hierarquia por tamanho.

## Stack e restrições técnicas

- **Monorepo:** `api/` e `app/` no mesmo repositório.
- **API:** Python 3.12, uv, FastAPI, Pydantic, PostgreSQL. Type checking com pyright strict.
- **App:** Expo (React Native) para iOS, Android e Web, com TypeScript strict e ESLint.
- **Tempo real:** webhook da Pluggy para a API; SSE da API para o app (`react-native-sse`); push (Expo Notifications e Web Push) quando o app está em segundo plano.
- **LLM:** Claude com tool calling; todas as tools são de consulta.
- **Dependências novas** entram só com justificativa no plano e precisam passar no `pip-audit`.

## Fluxo de desenvolvimento e quality gate

- **Spec antes de código:** toda mudança nasce de uma issue que vira `spec.md`, `plan.md` e `tasks.md` via Spec Kit. Dúvidas viram perguntas na issue; a spec só avança quando estão respondidas.
- **Aprovação do plano:** o PR com os artefatos da spec, quando aprovado e mergeado, é o plano aprovado. Só então o `implement` roda.
- **Quality gate:** ruff (lint e formatação), pyright strict, pytest com cobertura ≥ 85%, bandit, pip-audit, ESLint, tsc e o script de limites de linhas. Roda no pre-commit, no Stop hook do Claude Code e na CI, e bloqueia o merge quando falha.
- **Sem atalhos:** é proibido afrouxar regra, adicionar `# noqa`, `# type: ignore` ou `eslint-disable` para passar no gate.
- **Merge é humano:** agentes abrem PRs, mas nunca fazem merge.

## Governança

- Esta constitution prevalece sobre qualquer outra prática ou documento do repositório; `CLAUDE.md` e `docs/padroes-de-codigo.md` detalham como aplicá-la.
- Todo `plan.md` preenche o "Constitution Check" citando os princípios afetados. Violações dos princípios IV, V, VII e VIII só entram com justificativa na tabela de complexidade; I, II e VI não admitem exceção.
- Mudanças nesta constitution entram por PR, com versão semântica: MAJOR para remover ou redefinir princípio, MINOR para princípio ou seção nova, PATCH para esclarecimentos.

**Versão**: 1.0.0 | **Ratificada**: 2026-12-12 | **Última alteração**: 2026-12-12
