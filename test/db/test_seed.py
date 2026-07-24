"""Tests for database seeding helpers."""

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db.seed import seed_if_empty
from models.product import Product


@pytest.mark.unit
def test_seed_if_empty_inserts_and_skips(db_session: Session) -> None:
    """Seed inserts sample rows once and skips when data exists."""
    seed_if_empty(db_session)
    count = db_session.scalar(select(func.count()).select_from(Product))
    assert count == 4

    seed_if_empty(db_session)
    count_again = db_session.scalar(select(func.count()).select_from(Product))
    assert count_again == 4
