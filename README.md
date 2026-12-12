# Fine

Assistente de finanças pessoais por chat, **somente leitura**: lê contas, cartões e investimentos via Open Finance (agregador Pluggy) e responde a perguntas em linguagem natural com Claude. Projeto de estudo.

## Estrutura

```
api/       FastAPI + uv + Pydantic (casos de uso + MVC)
app/       Expo (React Native): iOS, Android e Web
scripts/   ferramentas do quality gate
docs/      padrões e decisões
.github/   CI (quality gate) e, na próxima etapa, a fábrica de software
```

## Pré-requisitos

- [uv](https://docs.astral.sh/uv/)
- Node.js LTS
- Git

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
