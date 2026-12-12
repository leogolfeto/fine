"""Ponto de entrada do servidor (fora da cobertura: só liga o uvicorn)."""

import uvicorn


def run() -> None:
    uvicorn.run("fine_api.app:create_app", factory=True, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    run()
