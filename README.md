# Fine

Assistente de finanças pessoais por chat, **somente leitura**: lê contas, cartões e investimentos via Open Finance (agregador Pluggy) e responde a perguntas em linguagem natural com Claude. Projeto de estudo.

## Estrutura

```
api/       FastAPI + uv + Pydantic (casos de uso + MVC)
app/       Expo (React Native): iOS, Android e Web
scripts/   ferramentas do quality gate
docs/      padrões e decisões
.github/   CI (quality gate) e a fábrica de software (ver docs/fabrica.md)
```

## Spec-driven development

O projeto usa o [Spec Kit](https://github.com/github/spec-kit). As regras do projeto estão na [constitution](.specify/memory/constitution.md); cada feature passa por `/speckit-specify`, `/speckit-clarify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze` e `/speckit-implement` no Claude Code, com os artefatos em `specs/`.

Para atualizar o Spec Kit: `uv tool upgrade specify-cli` e `specify init --here --force --integration claude --script sh`; revise o diff antes de commitar, para garantir que a constitution foi preservada.

## Pré-requisitos

- [uv](https://docs.astral.sh/uv/)
- Node.js LTS
- Git (no Windows, com Git Bash: os scripts do Spec Kit são em bash)
- Spec Kit CLI: `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git`

## Rodando o quality gate

```bash
uv run --directory api pre-commit install   # uma vez: ativa os hooks no git
uv run --directory api pre-commit run --all-files
```

Ou por parte:

```bash
cd api && uv sync && uv run ruff check . ../scripts && uv run pyright && uv run pytest
cd app && npm install && npm run check
uv run --directory api python ../scripts/check_limits.py
```

As regras estão em [docs/padroes-de-codigo.md](docs/padroes-de-codigo.md).

## Rodando

```bash
uv run --directory api fine-api     # API em http://127.0.0.1:8000/health
npm --prefix app run web            # app no navegador
```
