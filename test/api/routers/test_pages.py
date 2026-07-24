"""Tests for HTML UI routes."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from schemas.inventory import ProductCreate
from services import inventory_service


@pytest.mark.api
def test_health_and_static_pages(client: TestClient) -> None:
    """Health and simple UI pages render successfully."""
    assert client.get('/health').status_code == 200
    assert client.get('/health').json() == {'status': 'ok'}
    assert client.get('/ui/products/new').status_code == 200
    assert client.get('/ui/upload').status_code == 200
    assert client.get('/ui/ws').status_code == 200


@pytest.mark.api
def test_index_and_product_detail(
    client: TestClient,
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """Index and product detail pages render with products."""
    created = inventory_service.create_product(db_session, product_create)
    index = client.get('/')
    assert index.status_code == 200
    assert b'Teclado' in index.content

    detail = client.get(f'/ui/products/{created.id}')
    assert detail.status_code == 200
    assert b'SKU-100' in detail.content


@pytest.mark.api
def test_product_create_from_form(client: TestClient) -> None:
    """HTML form create redirects to the home page."""
    response = client.post(
        '/ui/products',
        data={
            'sku': 'SKU-300',
            'name': 'Monitor',
            'description': '27 inch',
            'quantity': '3',
            'unit_price': '250.0',
            'category': 'screens',
            'is_active': 'true',
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers['location'] == '/'
