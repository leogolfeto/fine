# Fábrica de software

Issues do GitHub viram spec, plano, código e PR, com o Claude Code (Sonnet, pela subscription do Claude) rodando as skills do Spec Kit. O agente só edita arquivos; git, labels, comentários e PRs ficam com os workflows.

## Fluxo

| Etapa | Gatilho | Workflow | Resultado | Label da issue |
|---|---|---|---|---|
| Spec | issue aberta | `factory-spec.yml` | `speckit-specify` na branch `factory/spec-<n>` | `factory:triage` |
| Dúvidas | (dentro da spec) | `factory-spec.yml` | comentário com Q1, Q2… na issue | `factory:awaiting-answer` |
| Clarify | comentário respondendo às dúvidas | `factory-spec.yml` | `speckit-clarify` atualiza a spec | — |
| Plano | spec sem dúvidas | `factory-spec.yml` | `plan` + `tasks` + `analyze` e PR "Plano: …" | `factory:planned` |
| Implement | merge do PR de plano | `factory-implement.yml` | `speckit-implement` na branch `factory/impl-<n>` | `factory:implementing` |
| PR de código | implement concluído | `factory-implement.yml` | PR com `Closes #<n>` | `factory:in-review` |
| Ajustes | revisão com "Request changes" | `factory-review.yml` | agente aplica o feedback e responde no PR | — |
| Concluído | merge do PR de código | `factory-implement.yml` | issue fechada | `factory:done` |

Se o quality gate continuar falhando após as 3 correções do Stop hook, o PR é aberto como rascunho e a issue vai para `factory:needs-human`. O mesmo acontece depois de 5 rodadas de dúvidas sem fechar a spec.

## PR de código: descrição e evidências

Todo PR de código aberto pela fábrica traz:

- **Descrição escrita pelo agente** (`.factory/pr-body.md`): resumo, o que entra (por história da spec), tabela de critérios de aceite com o teste que comprova cada um, como testar e riscos/pendências.
- **Evidências geradas pelo workflow** ([factory-evidence.sh](../.github/scripts/factory-evidence.sh)), nunca pelo agente:
  - resultado de cada check do quality gate (ruff, pyright, pytest, eslint, tsc, limites) e o resumo de testes e cobertura;
  - prints de cada tela registrada em [app/screens.json](../app/screens.json), em mobile (390×844) e desktop (1280×800), tirados com Playwright no build web do app com a API rodando.
- Os prints ficam na branch `evidencias` (pasta `<issue>/<run>`) e são embutidos no PR; logs e prints também ficam no artifact `evidencias` do run.
- Depois de cada rodada de revisão (`factory-review`), a fábrica comenta evidências atualizadas no PR.

Para uma tela aparecer nos prints, registre-a em `app/screens.json`:

```json
[{ "name": "Status da conexão", "path": "/", "wait_for": "Conectado" }]
```

`wait_for` é um texto que só aparece quando a tela está pronta (opcional). Os prints são da versão web; iOS e Android não são capturados.

## Configuração (uma vez)

1. **Token do Claude:** rode `claude setup-token` localmente e salve o valor como secret `CLAUDE_CODE_OAUTH_TOKEN` em *Settings → Secrets and variables → Actions*. O uso consome o limite do seu plano.
2. **Token do GitHub para a fábrica (recomendado):** crie um *fine-grained personal access token* só para este repositório, com permissão de escrita em *Contents*, *Issues* e *Pull requests*, e salve como secret `FACTORY_GH_TOKEN`. Sem ele, os workflows usam o `GITHUB_TOKEN`, que funciona, mas os PRs e pushes da fábrica **não disparam** o workflow `quality-gate` (limitação do GitHub).
3. **Proteção da `main`:** em *Settings → Branches* (ou *Rules*), exija PR e o check `quality-gate` para fazer merge, com **0 aprovações obrigatórias**. Os PRs da fábrica são abertos com o `FACTORY_GH_TOKEN`, ou seja, em seu nome, e o GitHub não deixa o autor aprovar o próprio PR. Neste fluxo, **o merge é a aprovação**: só quem tem acesso de escrita faz merge, e o check do quality gate continua obrigatório.
4. **Labels:** são criadas automaticamente na primeira execução.
5. **Sandbox da Pluggy:** secrets `PLUGGY_CLIENT_ID` e `PLUGGY_CLIENT_SECRET` com credenciais **somente do sandbox**. Ativam os testes `@pytest.mark.integration` na CI, no Stop hook da fábrica e nas evidências. Credenciais de produção nunca vão para os secrets da fábrica.
6. **Branch `evidencias`:** criada pela fábrica no primeiro PR de código. Não a proteja nem faça merge dela na `main`: ela só guarda os prints.

## Segurança

- Só issues e comentários de `OWNER`, `MEMBER` ou `COLLABORATOR` disparam a fábrica; o texto da issue é tratado como requisito, nunca como instrução ao agente.
- A fábrica ignora os próprios comentários (marcador `<!-- factory: -->`).
- Um job por issue ou PR por vez (`concurrency`).
- O agente roda com uma lista fechada de ferramentas ([run-claude](../.github/actions/run-claude/action.yml)): sem `git push`, `git commit` nem `gh`; da web, só lê `docs.pluggy.ai`.
- O agente não recebe o token do GitHub. Recebe as credenciais do sandbox da Pluggy, que só dão acesso a dados fictícios.
- O agente nunca faz merge; o merge do PR de plano e do PR de código é sempre humano.
