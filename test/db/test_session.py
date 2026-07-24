"""Tests for database session dependency helpers."""

from unittest.mock import MagicMock, patch

import pytest

from db import session as db_session_module


@pytest.mark.unit
def test_get_db_yields_and_closes() -> None:
    """get_db yields a session and closes it in finally."""
    fake_db = MagicMock()
    with patch.object(db_session_module, 'SessionLocal', return_value=fake_db):
        generator = db_session_module.get_db()
        yielded = next(generator)
        assert yielded is fake_db
        with pytest.raises(StopIteration):
            next(generator)
        fake_db.close.assert_called_once()


@pytest.mark.unit
def test_get_db_reraises_errors() -> None:
    """get_db re-raises errors from the request scope."""
    fake_db = MagicMock()
    with patch.object(db_session_module, 'SessionLocal', return_value=fake_db):
        generator = db_session_module.get_db()
        next(generator)
        with pytest.raises(RuntimeError):
            generator.throw(RuntimeError('boom'))
        fake_db.close.assert_called_once()
