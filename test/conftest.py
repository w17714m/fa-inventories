"""Shared pytest fixtures for the inventory API tests."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from db.base import Base
from db.session import get_db
from runner import app
from schemas.inventory import ProductCreate


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Provide an isolated in-memory SQLAlchemy session."""
    engine = create_engine(
        'sqlite://',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
    session = testing_session()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Provide a TestClient wired to the in-memory database."""

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def api_headers() -> dict[str, str]:
    """Return headers with a valid API key."""
    return {'X-API-Key': 'demo_api_key'}


@pytest.fixture()
def product_payload() -> dict[str, object]:
    """Return a valid product create payload."""
    return {
        'sku': 'SKU-100',
        'name': 'Teclado',
        'description': 'Teclado mecanico',
        'quantity': 10,
        'unit_price': 120.5,
        'category': 'peripherals',
        'is_active': True,
    }


@pytest.fixture()
def product_create(product_payload: dict[str, object]) -> ProductCreate:
    """Return a ProductCreate schema instance."""
    return ProductCreate.model_validate(product_payload)
