"""Verifica os limites de tamanho da constitution do Fine.

- Arquivo: aviso acima de 300 linhas, erro acima de 350.
- Função Python: erro acima de 30 linhas (no TypeScript, o ESLint cuida disso).

Uso: python scripts/check_limits.py
Verifica os arquivos versionados e os novos que não estão no .gitignore.
"""

import ast
import io
import subprocess
import sys
from pathlib import Path

FILE_WARN_LINES = 300
FILE_MAX_LINES = 350
FUNCTION_MAX_LINES = 30
CHECKED_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx"}
# Código de terceiros gerado pelo Spec Kit: atualizado pelo CLI, não editado por nós.
VENDORED_PREFIXES = (".specify/", ".claude/skills/")

FunctionNode = ast.FunctionDef | ast.AsyncFunctionDef


def run_git(args: list[str], cwd: Path) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def list_checked_files(root: Path) -> list[Path]:
    listing = run_git(["ls-files", "--cached", "--others", "--exclude-standard"], root)
    own_files = [line for line in listing.splitlines() if not line.startswith(VENDORED_PREFIXES)]
    paths = [root / line for line in own_files]
    return [path for path in paths if path.suffix in CHECKED_SUFFIXES and path.is_file()]


def check_file_length(name: str, line_count: int) -> tuple[list[str], list[str]]:
    if line_count > FILE_MAX_LINES:
        return [f"{name}: {line_count} linhas (máximo {FILE_MAX_LINES})"], []
    if line_count > FILE_WARN_LINES:
        return [], [f"{name}: {line_count} linhas (alvo {FILE_WARN_LINES}); divida o arquivo"]
    return [], []


def count_function_lines(function: FunctionNode) -> int:
    last_line = function.end_lineno or function.lineno
    return last_line - function.lineno + 1


def check_python_functions(name: str, source: str) -> list[str]:
    tree = ast.parse(source, filename=name)
    functions = [node for node in ast.walk(tree) if isinstance(node, FunctionNode)]
    long_functions = [fn for fn in functions if count_function_lines(fn) > FUNCTION_MAX_LINES]
    return [
        f"{name}:{fn.lineno}: função {fn.name} com {count_function_lines(fn)} linhas "
        f"(máximo {FUNCTION_MAX_LINES})"
        for fn in long_functions
    ]


def check_file(path: Path, root: Path) -> tuple[list[str], list[str]]:
    name = path.relative_to(root).as_posix()
    source = path.read_text(encoding="utf-8")
    errors, warnings = check_file_length(name, len(source.splitlines()))
    if path.suffix == ".py":
        errors += check_python_functions(name, source)
    return errors, warnings


def use_utf8_output() -> None:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def main() -> int:
    use_utf8_output()
    root = Path(run_git(["rev-parse", "--show-toplevel"], Path.cwd()))
    errors: list[str] = []
    warnings: list[str] = []
    for path in list_checked_files(root):
        file_errors, file_warnings = check_file(path, root)
        errors += file_errors
        warnings += file_warnings
    for message in warnings:
        print(f"AVISO {message}")
    for message in errors:
        print(f"ERRO  {message}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
