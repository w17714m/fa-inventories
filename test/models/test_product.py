"""Tests for product model helpers."""

from datetime import datetime, timezone

import pytest

from models.product import utc_now


@pytest.mark.unit
def test_utc_now_returns_timezone_aware_datetime() -> None:
    """utc_now returns a timezone-aware UTC datetime."""
    value = utc_now()
    assert isinstance(value, datetime)
    assert value.tzinfo == timezone.utc
