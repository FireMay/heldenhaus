"""Schnittstelle der App. Jeder Benutzer handelt nur für den eigenen Helden."""

from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
import voluptuous as vol

from .const import DOMAIN
from .fehler import GameError
from .hub import Hub


@callback
def async_register(hass: HomeAssistant) -> None:
    for command in (ws_subscribe, ws_op, ws_starter, ws_lexikon, ws_sage, ws_yearbook):
        websocket_api.async_register_command(hass, command)


def _hub(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> Hub | None:
    hub = hass.data.get(DOMAIN)
    if hub is None:
        connection.send_error(msg["id"], "nicht_bereit", "Heldenhaus ist in Home Assistant noch nicht eingerichtet.")
    return hub


@websocket_api.websocket_command({vol.Required("type"): "heldenhaus/subscribe"})
@callback
def ws_subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Spielstand jetzt und nach jeder Änderung schicken."""
    if (hub := _hub(hass, connection, msg)) is None:
        return
    uid = connection.user.id

    @callback
    def send() -> None:
        connection.send_message(websocket_api.event_message(msg["id"], hub.view(uid)))

    connection.subscriptions[msg["id"]] = hub.async_listen(send)
    connection.send_result(msg["id"], {"user": connection.user.name})
    send()


@websocket_api.websocket_command({vol.Required("type"): "heldenhaus/op", vol.Required("data"): dict})
@websocket_api.async_response
async def ws_op(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Eine Aktion ausführen, immer als angemeldeter Benutzer."""
    if (hub := _hub(hass, connection, msg)) is None:
        return
    try:
        result = await hub.async_apply(connection.user.id, msg["data"])
    except GameError as err:
        connection.send_error(msg["id"], err.code, err.message)
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): "heldenhaus/starter"})
@callback
def ws_starter(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    if (hub := _hub(hass, connection, msg)) is None:
        return
    connection.send_result(msg["id"], list(hub.game.starter.values()))


@websocket_api.websocket_command({vol.Required("type"): "heldenhaus/lexikon"})
@callback
def ws_lexikon(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Karten, Bosse, Klassen und alle übrigen festen Texte."""
    if (hub := _hub(hass, connection, msg)) is None:
        return
    connection.send_result(msg["id"], hub.game.lex)


@websocket_api.websocket_command({vol.Required("type"): "heldenhaus/sage"})
@callback
def ws_sage(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Alle Kapitel der Heldensage, auch die von vor Jahren."""
    if (hub := _hub(hass, connection, msg)) is None:
        return
    connection.send_result(msg["id"], hub.game.state["chapters"])


@websocket_api.websocket_command({vol.Required("type"): "heldenhaus/jahrbuch", vol.Required("jahr"): vol.Match(r"^\d{4}$")})
@callback
def ws_yearbook(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Alles, was in ein gedrucktes Jahrbuch gehört."""
    if (hub := _hub(hass, connection, msg)) is None:
        return
    if (book := hub.game.yearbook(msg["jahr"])) is None:
        connection.send_error(msg["id"], "leer", "Für dieses Jahr steht noch nichts im Buch.")
        return
    connection.send_result(msg["id"], book)
