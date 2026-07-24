"""Unit tests for inventory_service."""

import uuid
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from schemas.inventory import (
    ProductCreate,
    ProductReplace,
    ProductUpdate,
    StockAdjust,
)
from services import inventory_service


@pytest.mark.unit
def test_create_get_list_and_filters(
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """Create, fetch and filter products through the service."""
    created = inventory_service.create_product(db_session, product_create)
    other = inventory_service.create_product(
        db_session,
        ProductCreate(
            sku='SKU-200',
            name='Mouse',
            description=None,
            quantity=2,
            unit_price=40.0,
            category='gaming',
            is_active=False,
        ),
    )

    assert inventory_service.get_product(db_session, created.id).sku == 'SKU-100'
    assert inventory_service.get_by_sku(db_session, 'SKU-200') is not None
    assert inventory_service.get_by_sku(db_session, 'missing') is None

    filtered = inventory_service.list_products(
        db_session,
        q='Teclado',
        category='peripherals',
        min_qty=5,
        max_qty=20,
        is_active=True,
        skip=0,
        limit=10,
    )
    assert len(filtered) == 1
    assert filtered[0].id == created.id
    assert other.sku == 'SKU-200'


@pytest.mark.unit
def test_update_replace_delete_and_stock(
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """Cover update, replace, stock adjust and delete paths."""
    created = inventory_service.create_product(db_session, product_create)

    updated = inventory_service.update_product(
        db_session,
        created.id,
        ProductUpdate(name='Teclado Pro', quantity=8),
    )
    assert updated.name == 'Teclado Pro'
    assert updated.quantity == 8

    replaced = inventory_service.replace_product(
        db_session,
        created.id,
        ProductReplace(),
    )
    assert replaced.id == created.id

    adjusted = inventory_service.adjust_stock(
        db_session,
        created.id,
        StockAdjust(delta=2, reason='restock'),
    )
    assert adjusted.quantity == 10

    with pytest.raises(HTTPException) as negative_stock:
        inventory_service.adjust_stock(
            db_session,
            created.id,
            StockAdjust(delta=-100, reason='bad'),
        )
    assert negative_stock.value.status_code == 400

    inventory_service.delete_product(db_session, created.id)
    with pytest.raises(HTTPException) as missing:
        inventory_service.get_product(db_session, created.id)
    assert missing.value.status_code == 404


@pytest.mark.unit
def test_set_image_and_export_dicts(
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """Attach image filename and export products as dictionaries."""
    created = inventory_service.create_product(db_session, product_create)
    with_image = inventory_service.set_image_filename(
        db_session,
        created.sku,
        'sku-100.png',
    )
    assert with_image.image_filename == 'sku-100.png'

    with pytest.raises(HTTPException) as missing_sku:
        inventory_service.set_image_filename(db_session, 'NOPE', 'x.png')
    assert missing_sku.value.status_code == 404

    rows = inventory_service.all_products_as_dicts(db_session)
    assert len(rows) == 1
    assert rows[0]['sku'] == 'SKU-100'
    assert 'created_at' in rows[0]
    assert 'updated_at' in rows[0]


@pytest.mark.unit
def test_create_duplicate_sku_raises_conflict(
    db_session: Session,
    product_create: ProductCreate,
) -> None:
    """Creating a duplicated SKU must raise HTTP 409."""
    inventory_service.create_product(db_session, product_create)
    with pytest.raises(HTTPException) as conflict:
        inventory_service.create_product(db_session, product_create)
    assert conflict.value.status_code == 409


@pytest.mark.unit
def test_replace_integrity_error_is_mapped() -> None:
    """IntegrityError on replace must become HTTP 409."""
    product = MagicMock()
    db = MagicMock()
    db.get.return_value = product
    db.commit.side_effect = IntegrityError('stmt', {}, Exception('dup'))

    with pytest.raises(HTTPException) as conflict:
        inventory_service.replace_product(
            db,
            uuid.uuid4(),
            ProductReplace(),
        )
    assert conflict.value.status_code == 409
    db.rollback.assert_called_once()


@pytest.mark.unit
def test_get_product_not_found(db_session: Session) -> None:
    """Fetching an unknown product id raises HTTP 404."""
    with pytest.raises(HTTPException) as missing:
        inventory_service.get_product(db_session, uuid.uuid4())
    assert missing.value.status_code == 404
