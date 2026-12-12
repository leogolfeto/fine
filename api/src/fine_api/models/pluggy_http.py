"""Funções de apoio para falar HTTP com a Pluggy e traduzir falhas em erros do Fine."""

from collections.abc import Callable
from http import HTTPStatus
from typing import Any, cast

import httpx2

from fine_api.models.api_error import (
    AUTH_FAILED,
    RATE_LIMITED,
    UNAVAILABLE,
    ApiError,
    ErrorKind,
)

JsonObject = dict[str, Any]


async def send(http: httpx2.AsyncClient, method: str, path: str, **kwargs: Any) -> httpx2.Response:
    try:
        return await http.request(method, path, **kwargs)
    except httpx2.HTTPError as exc:
        raise ApiError(UNAVAILABLE) from exc


def error_for_status(status: int, client_error: ErrorKind) -> ErrorKind:
    if status == HTTPStatus.UNAUTHORIZED:
        return AUTH_FAILED
    if status == HTTPStatus.TOO_MANY_REQUESTS:
        return RATE_LIMITED
    if status >= HTTPStatus.INTERNAL_SERVER_ERROR:
        return UNAVAILABLE
    return client_error


def check_response(response: httpx2.Response, client_error: ErrorKind) -> None:
    if response.status_code >= HTTPStatus.BAD_REQUEST:
        raise ApiError(error_for_status(response.status_code, client_error))


def json_object(response: httpx2.Response) -> JsonObject:
    try:
        body = response.json()
    except ValueError as exc:
        raise ApiError(UNAVAILABLE) from exc
    if not isinstance(body, dict):
        raise ApiError(UNAVAILABLE)
    return cast(JsonObject, body)


def text_field(body: JsonObject, name: str) -> str:
    value = body.get(name)
    if not isinstance(value, str) or not value:
        raise ApiError(UNAVAILABLE)
    return value


def result_rows(body: JsonObject) -> list[JsonObject]:
    results = body.get("results")
    if not isinstance(results, list):
        raise ApiError(UNAVAILABLE)
    return cast(list[JsonObject], results)


def map_rows[T](factory: Callable[[JsonObject], T], rows: list[JsonObject]) -> list[T]:
    try:
        return [factory(row) for row in rows]
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError) as exc:
        raise ApiError(UNAVAILABLE) from exc
