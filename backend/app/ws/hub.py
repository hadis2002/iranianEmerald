from __future__ import annotations

import logging
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect

log = logging.getLogger(__name__)


class TicketHub:
    def __init__(self) -> None:
        self.rooms: dict[str, set[WebSocket]] = {}
        self.inboxes: dict[str, set[WebSocket]] = {}

    async def connect(self, ticket_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(ticket_id, set()).add(websocket)

    async def connect_inbox(self, key: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.inboxes.setdefault(key, set()).add(websocket)

    def disconnect(self, ticket_id: str, websocket: WebSocket) -> None:
        room = self.rooms.get(ticket_id)
        if room:
            room.discard(websocket)
            if not room:
                self.rooms.pop(ticket_id, None)
        inbox = self.inboxes.get(ticket_id)
        if inbox:
            inbox.discard(websocket)
            if not inbox:
                self.inboxes.pop(ticket_id, None)

    def disconnect_inbox(self, key: str, websocket: WebSocket) -> None:
        room = self.inboxes.get(key)
        if not room:
            return
        room.discard(websocket)
        if not room:
            self.inboxes.pop(key, None)

    async def broadcast(self, ticket_id: str, payload: dict[str, Any]) -> None:
        targets = set(self.rooms.get(ticket_id, ()))
        ticket = payload.get("ticket") or {}
        user_id = ticket.get("user_id")
        if user_id:
            targets |= set(self.inboxes.get(str(user_id), ()))
        targets |= set(self.inboxes.get("admin", ()))
        dead: list[WebSocket] = []
        for socket in targets:
            try:
                await socket.send_json(payload)
            except (WebSocketDisconnect, RuntimeError, OSError):
                dead.append(socket)
        for socket in dead:
            self.disconnect(ticket_id, socket)
            self.disconnect_inbox("admin", socket)
            if user_id:
                self.disconnect_inbox(str(user_id), socket)


hub = TicketHub()
