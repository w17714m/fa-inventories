"""Unit tests for the websocket connection hub."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from services.ws_hub import ConnectionHub


@pytest.mark.unit
@pytest.mark.asyncio
async def test_connect_disconnect_and_broadcast() -> None:
    """Hub connects, broadcasts and removes failed sockets."""
    hub = ConnectionHub()
    healthy = MagicMock()
    healthy.accept = AsyncMock()
    healthy.send_text = AsyncMock()

    broken = MagicMock()
    broken.accept = AsyncMock()
    broken.send_text = AsyncMock(side_effect=RuntimeError('boom'))

    await hub.connect(healthy)
    await hub.connect(broken)
    assert healthy in hub.active
    assert broken in hub.active

    await hub.broadcast({'type': 'ping'})
    healthy.send_text.assert_awaited()
    assert broken not in hub.active
    assert healthy in hub.active

    hub.disconnect(healthy)
    assert healthy not in hub.active
    hub.disconnect(healthy)
