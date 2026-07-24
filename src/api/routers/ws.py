"""WebSocket endpoints for inventory events."""

import json

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    WebSocketException,
    status,
)

from services.ws_hub import hub

router = APIRouter(tags=['websocket'])


@router.websocket('/ws/inventory')
async def inventory_ws(websocket: WebSocket) -> None:
    """Handle inventory websocket connections and ping actions."""
    await hub.connect(websocket)
    try:
        await websocket.send_text(
            json.dumps({'type': 'connected', 'message': 'inventory-ws-ready'})
        )
        while True:
            raw = await websocket.receive_text()
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise WebSocketException(
                    code=status.WS_1008_POLICY_VIOLATION,
                    reason='Invalid JSON',
                ) from exc

            action = payload.get('action')
            if action == 'ping':
                await websocket.send_text(json.dumps({'type': 'pong'}))
                continue

            raise WebSocketException(
                code=status.WS_1008_POLICY_VIOLATION,
                reason='Unsupported action',
            )
    except WebSocketDisconnect:
        hub.disconnect(websocket)
