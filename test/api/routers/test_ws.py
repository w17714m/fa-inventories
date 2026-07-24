"""Tests for inventory websocket endpoint."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.api
def test_inventory_ws_ping_and_invalid_actions(client: TestClient) -> None:
    """Websocket accepts ping and rejects invalid payloads/actions."""
    with client.websocket_connect('/ws/inventory') as websocket:
        connected = websocket.receive_json()
        assert connected['type'] == 'connected'

        websocket.send_json({'action': 'ping'})
        pong = websocket.receive_json()
        assert pong['type'] == 'pong'

        with pytest.raises(Exception):
            websocket.send_text('not-json')
            websocket.receive_text()

    with client.websocket_connect('/ws/inventory') as websocket:
        websocket.receive_json()
        with pytest.raises(Exception):
            websocket.send_json({'action': 'unknown'})
            websocket.receive_text()
