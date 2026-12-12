"""Erros padronizados do Fine: código estável e mensagem em português, sem detalhes internos."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ErrorKind:
    status_code: int
    code: str
    message: str


class ApiError(Exception):
    def __init__(self, kind: ErrorKind) -> None:
        super().__init__(kind.code)
        self.kind = kind


NOT_CONFIGURED = ErrorKind(
    503, "pluggy_not_configured", "A integração com a Pluggy não está configurada."
)
AUTH_FAILED = ErrorKind(503, "pluggy_auth_failed", "Não foi possível autenticar na Pluggy.")
RATE_LIMITED = ErrorKind(
    503, "pluggy_rate_limited", "A Pluggy limitou as requisições. Tente novamente em instantes."
)
UNAVAILABLE = ErrorKind(502, "pluggy_unavailable", "A Pluggy está indisponível no momento.")
ITEM_NOT_FOUND = ErrorKind(404, "item_not_found", "Conexão não encontrada.")
ITEM_UNAVAILABLE = ErrorKind(
    409,
    "item_unavailable",
    "A conexão precisa ser renovada: o consentimento expirou, foi revogado ou há um erro.",
)
INVALID_EVENT = ErrorKind(400, "invalid_event", "Evento de webhook malformado.")
UNAUTHORIZED = ErrorKind(401, "unauthorized", "Não autorizado.")
