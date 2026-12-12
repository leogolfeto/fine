"""Caso de uso: registrar um evento de webhook da Pluggy (só log; sem persistência)."""

import logging

from fine_api.models.pluggy_event import PluggyEvent

logger = logging.getLogger("fine_api.pluggy_webhook")


def register_pluggy_event(event: PluggyEvent) -> None:
    # %r escapa quebras de linha: os valores vêm de fora.
    logger.info(
        "pluggy_webhook event=%r event_id=%r item_id=%r",
        event.event,
        event.event_id,
        event.item_id,
    )
