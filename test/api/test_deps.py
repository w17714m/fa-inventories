"""Tests for API dependency helpers."""

import pytest
from fastapi import HTTPException

from api.deps import read_session_id, require_api_key


@pytest.mark.unit
def test_require_api_key_valid_and_invalid() -> None:
    """API key helper accepts the configured key and rejects others."""
    assert require_api_key('demo_api_key') == 'demo_api_key'
    with pytest.raises(HTTPException) as missing:
        require_api_key(None)
    assert missing.value.status_code == 401
    with pytest.raises(HTTPException) as invalid:
        require_api_key('wrong')
    assert invalid.value.status_code == 401


@pytest.mark.unit
def test_read_session_id() -> None:
    """Session helper returns the provided cookie value."""
    assert read_session_id('session-1') == 'session-1'
    assert read_session_id(None) is None
