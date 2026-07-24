"""WebSocket connection hub for inventory broadcasts."""

import json
from typing import Any

from fastapi import WebSocket


class ConnectionHub:
    """Manage active websocket connections and broadcasts."""

    def __init__(self) -> None:
        """Initialize an empty connection set."""
        self.active: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        """Accept and register a websocket connection.

        Args:
            websocket: Client websocket to accept.
        """
        await websocket.accept()
        self.active.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove a websocket connection if it is registered.

        Args:
            websocket: Client websocket to remove.
        """
        if websocket in self.active:
            self.active.remove(websocket)

    async def broadcast(self, payload: dict[str, Any]) -> None:
        """Send a JSON payload to all active connections.

        Failed sockets are disconnected automatically.

        Args:
            payload: JSON-serializable event payload.
        """
        message = json.dumps(payload, default=str)
        err_try: list[WebSocket] = []
        for ws in self.active:
            try:
                await ws.send_text(message)
            except Exception as e:
                print(f'Error al enviar {e}')
                err_try.append(ws)

        for websocket in err_try:
            self.disconnect(websocket)


hub = ConnectionHub()
