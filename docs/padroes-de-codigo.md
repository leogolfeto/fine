# Padrões de código do Fine

Detalha como aplicar a [constitution](../.specify/memory/constitution.md), que é a fonte das regras. Valem para todo o monorepo (Python e TypeScript). O quality gate aplica as que dá para medir; as demais são checadas na revisão do PR.

| Regra | Limite | Como é aplicada |
|---|---|---|
| Tamanho de arquivo | alvo 300 linhas, bloqueio acima de 350 | `scripts/check_limits.py` (aviso e erro) e ESLint `max-lines` |
| Tamanho de função | 20 a 30 linhas, bloqueio acima de 30 | `scripts/check_limits.py` (Python) e ESLint `max-lines-per-function` |
| Complexidade ciclomática | no máximo 4 | ruff `C901` (`max-complexity = 4`) e ESLint `complexity` |
| Tipagem | strict | pyright `strict` e `tsc` com `strict: true` |
| Cobertura de testes | no mínimo 85% | `pytest-cov --cov-fail-under=85` |
| Segurança | sem achados | `bandit` e `pip-audit` |

## Princípios

- **KISS e DRY** são os pilares: a solução mais simples que resolve, sem duplicar regra de negócio.
- **Arquivos divididos por responsabilidade**, nunca por contagem de linhas. Exemplo: um caso de uso por arquivo.
- **Nomes descritivos e coesos**: o nome diz o que a função faz, e a função faz só isso.
- **Testes de comportamento**: entrada → saída pela interface pública (HTTP, função do caso de uso). Não se testam detalhes de implementação, como chamadas internas ou estrutura de classes.

## Arquitetura: casos de uso + MVC (API)

```
View  <-  Controller  ->  Caso de uso  ->  Model
```

| Camada | Pasta | Papel |
|---|---|---|
| Controller | `api/src/fine_api/controllers/` | Rotas FastAPI: recebe a requisição e chama o caso de uso |
| Caso de uso | `api/src/fine_api/use_cases/` | Uma regra de negócio por arquivo |
| Model | `api/src/fine_api/models/` | Entidades Pydantic e repositórios |
| View | `api/src/fine_api/views/` | Formato das respostas e dos eventos SSE |

A rota `/health` é o exemplo de referência das quatro camadas.

## Design system do app

O app segue [design-system/circle.design.md](design-system/circle.design.md) (formato DESIGN.md).

- **Tokens são a fonte da verdade:** cores, tipografia, radius, spacing e componentes vêm do arquivo. Nada de cor, tamanho de fonte ou raio solto no código; tudo sai de um módulo de tema gerado a partir desses tokens.
- **Fonte:** a Circularxx é licenciada e não entra no projeto. Use o substituto indicado no próprio arquivo: **Nunito**.
- **Só a linguagem visual:** nada de marca, logo, nomes de produto ou textos da Circle. O Fine tem identidade própria.
- **Adaptação para mobile:** o arquivo descreve um site de marketing. Em telas pequenas, reduza a escala de display (ex.: não usar 80px no celular), mantendo a hierarquia por tamanho e o peso máximo de 500 em títulos.
- **Do's and Don'ts do arquivo valem:** aubergine (`primary`) como texto e botão, superfícies levemente tingidas em vez de branco puro, azul (`gumdrop-blue`) só para dados e estados ativos, violeta nunca como botão, sem modo escuro.

## Produto

- **Somente leitura**: nenhuma ação financeira; o consentimento pede só escopos de dados.
- **Sem recomendação de ativos**: o Fine informa e analisa; recomendação personalizada é atividade regulada pela CVM.
- Credenciais da Pluggy só no backend, via variável de ambiente; nunca no app nem no repositório.
