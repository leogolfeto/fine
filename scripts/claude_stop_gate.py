"""Stop hook do Claude Code: roda o quality gate nas partes do monorepo que mudaram.

- `api/` ou `scripts/` alterados: ruff, ruff format, pyright e pytest.
- `app/` alterado: ESLint e tsc (npm run check).
- Qualquer alteração: limites de linhas.

Se algum check falhar, sai com código 2 e o erro no stderr: o Claude Code
devolve o erro ao agente, que continua o turno para corrigir. Depois de
3 bloqueios seguidos, libera o fim do turno para não entrar em loop.
"""

import io
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

MAX_CONSECUTIVE_BLOCKS = 3
BLOCK_EXIT_CODE = 2
OUTPUT_TAIL_LINES = 40
STATE_FILE_NAME = "claude-stop-gate-blocks"
API_TOOLS = [
    ["ruff", "check", ".", "../scripts"],
    ["ruff", "format", "--check", ".", "../scripts"],
    ["pyright"],
    ["pytest", "-q"],
]


class Check(NamedTuple):
    command: list[str]
    folder: str


def run_command(command: list[str], cwd: Path) -> tuple[bool, str]:
    executable = shutil.which(command[0]) or command[0]
    result = subprocess.run(
        [executable, *command[1:]],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return result.returncode == 0, result.stdout + result.stderr


def read_git(args: list[str]) -> str:
    _, output = run_command(["git", *args], Path.cwd())
    return output.strip()


def list_changed_paths(root: Path) -> list[str]:
    _, output = run_command(["git", "status", "--porcelain"], root)
    return [line[3:] for line in output.splitlines()]


def plan_checks(changed_paths: list[str]) -> list[Check]:
    checks: list[Check] = []
    if any(path.startswith(("api/", "scripts/")) for path in changed_paths):
        checks += [Check(["uv", "run", *tool], "api") for tool in API_TOOLS]
    if any(path.startswith("app/") for path in changed_paths):
        checks.append(Check(["npm", "run", "check"], "app"))
    if changed_paths:
        checks.append(Check(["uv", "run", "python", "../scripts/check_limits.py"], "api"))
    return checks


def run_check(check: Check, root: Path) -> str:
    passed, output = run_command(check.command, root / check.folder)
    if passed:
        return ""
    tail = "\n".join(output.splitlines()[-OUTPUT_TAIL_LINES:])
    return f"$ (cd {check.folder} && {' '.join(check.command)})\n{tail}"


def read_block_count(state_file: Path) -> int:
    return int(state_file.read_text()) if state_file.exists() else 0


def report_failures(failures: list[str], state_file: Path) -> int:
    blocks = read_block_count(state_file) + 1
    if blocks > MAX_CONSECUTIVE_BLOCKS:
        state_file.unlink(missing_ok=True)
        print("Quality gate ainda falhando; liberado para revisão humana.", file=sys.stderr)
        return 0
    state_file.write_text(str(blocks))
    header = f"Quality gate falhou (bloqueio {blocks}/{MAX_CONSECUTIVE_BLOCKS})."
    print(f"{header} Corrija a causa antes de encerrar:\n", file=sys.stderr)
    print("\n\n".join(failures), file=sys.stderr)
    return BLOCK_EXIT_CODE


def use_utf8_output() -> None:
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")


def main() -> int:
    use_utf8_output()
    root = Path(read_git(["rev-parse", "--show-toplevel"]))
    state_file = Path(read_git(["rev-parse", "--absolute-git-dir"])) / STATE_FILE_NAME
    checks = plan_checks(list_changed_paths(root))
    failures = [failure for check in checks if (failure := run_check(check, root))]
    if not failures:
        state_file.unlink(missing_ok=True)
        return 0
    return report_failures(failures, state_file)


if __name__ == "__main__":
    sys.exit(main())
