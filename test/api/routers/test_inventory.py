"""Tests for inventory API router endpoints."""

import uuid
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from schemas.inventory import ProductCreate
from services import inventory_service

prefix = '/api/inventory'


@pytest.mark.api
def test_list_and_get_product(
    client: TestClient,
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """List and get product endpoints return created data."""
    created = inventory_service.create_product(db_session, product_create)
    listed = client.get(f'{prefix}/products')
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    detail = client.get(f'{prefix}/products/{created.id}')
    assert detail.status_code == 200
    assert detail.json()['sku'] == 'SKU-100'


@pytest.mark.api
def test_create_product_with_and_without_session(
    client: TestClient,
    api_headers: dict[str, str],
    product_payload: dict[str, object],
) -> None:
    """Create product sets session header for cookie and missing cases."""
    with_cookie = client.post(
        f'{prefix}/products',
        headers=api_headers,
        json=product_payload,
        cookies={'session_id': 'abc-123'},
    )
    assert with_cookie.status_code == 201
    assert with_cookie.headers['X-Session-Seen'] == 'abc-123'

    other = dict(product_payload)
    other['sku'] = 'SKU-101'
    without_cookie = client.post(
        f'{prefix}/products',
        headers=api_headers,
        json=other,
    )
    assert without_cookie.status_code == 201
    assert without_cookie.headers['X-Session-Seen'] == 'missing'


@pytest.mark.api
def test_create_product_unauthorized(client: TestClient) -> None:
    """Create product without API key returns 401."""
    response = client.post(f'{prefix}/products', json={})
    assert response.status_code == 401


@pytest.mark.api
def test_update_replace_delete_product(
    client: TestClient,
    api_headers: dict[str, str],
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """PATCH, PUT and DELETE product endpoints succeed."""
    created = inventory_service.create_product(db_session, product_create)

    patched = client.patch(
        f'{prefix}/products/{created.id}',
        headers=api_headers,
        json={'name': 'Teclado XL'},
    )
    assert patched.status_code == 200
    assert patched.json()['name'] == 'Teclado XL'

    replaced = client.put(
        f'{prefix}/products/{created.id}',
        headers=api_headers,
        json={},
    )
    assert replaced.status_code == 200

    deleted = client.delete(
        f'{prefix}/products/{created.id}',
        headers=api_headers,
    )
    assert deleted.status_code == 204


@pytest.mark.api
def test_adjust_stock_and_export(
    client: TestClient,
    api_headers: dict[str, str],
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """Adjust stock and export endpoints return accepted responses."""
    created = inventory_service.create_product(db_session, product_create)

    with patch(
        'api.routers.inventory.background_jobs.notify_stock_changed',
    ) as notify:
        adjusted = client.post(
            f'{prefix}/products/{created.id}/adjust-stock',
            headers=api_headers,
            json={'delta': 1, 'reason': 'sale'},
        )
        assert adjusted.status_code == 202
        assert adjusted.json()['quantity'] == 11
        notify.assert_called_once()

    with patch(
        'api.routers.inventory.background_jobs.export_products_csv',
    ) as export_csv:
        exported = client.get(f'{prefix}/export', headers=api_headers)
        assert exported.status_code == 202
        body = exported.json()
        assert body['job'] == 'export'
        assert body['file'].endswith('.csv')
        export_csv.assert_called_once()


@pytest.mark.api
def test_health_message(client: TestClient) -> None:
    """Health message endpoint returns inventory-ok payload."""
    response = client.get(f'{prefix}/health-message')
    assert response.status_code == 200
    assert response.json()['message'] == 'inventory-ok'
    assert response.headers['X-Inventory-Health'] == 'ok'


@pytest.mark.api
def test_get_unknown_product_returns_404(client: TestClient) -> None:
    """Unknown product id returns HTTP 404."""
    response = client.get(f'{prefix}/products/{uuid.uuid4()}')
    assert response.status_code == 404
