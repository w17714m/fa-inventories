"""Service layer for inventory product operations.

This module encapsulates CRUD, stock adjustments and export helpers
used by the FastAPI routers.
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Product, utc_now
from schemas.inventory import ProductCreate, ProductReplace, ProductUpdate, StockAdjust


def _get_product_or_404(db: Session, product_id: uuid.UUID) -> Product:
    """Load a product by id or raise HTTP 404.

    Args:
        db: Active SQLAlchemy session.
        product_id: Product identifier to look up.

    Returns:
        Product: Matching ORM product instance.

    Raises:
        HTTPException: When the product does not exist.
    """
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product not found',
        )
    return product


def get_by_sku(db: Session, sku: str) -> Product | None:
    """Return a product by SKU or None when missing.

    Args:
        db: Active SQLAlchemy session.
        sku: Stock keeping unit to search.

    Returns:
        Product | None: Matching product or None.
    """
    return db.scalar(select(Product).where(Product.sku == sku))


def list_products(
    db: Session,
    *,
    q: str | None,
    category: str | None,
    min_qty: int | None,
    max_qty: int | None,
    is_active: bool | None,
    skip: int,
    limit: int,
) -> list[Product]:
    """List products applying optional filters and pagination.

    Args:
        db: Active SQLAlchemy session.
        q: Free-text filter over name and SKU.
        category: Exact category filter.
        min_qty: Minimum quantity inclusive.
        max_qty: Maximum quantity inclusive.
        is_active: Active flag filter.
        skip: Number of rows to skip.
        limit: Maximum number of rows to return.

    Returns:
        list[Product]: Products matching the filters.
    """
    stmt: Select[tuple[Product]] = select(Product)
    if q:
        like = f'%{q}%'
        stmt = stmt.where(
            (Product.name.ilike(like)) | (Product.sku.ilike(like))
        )
    if category:
        stmt = stmt.where(Product.category == category)
    if min_qty is not None:
        stmt = stmt.where(Product.quantity >= min_qty)
    if max_qty is not None:
        stmt = stmt.where(Product.quantity <= max_qty)
    if is_active is not None:
        stmt = stmt.where(Product.is_active.is_(is_active))
    stmt = stmt.offset(skip).limit(limit).order_by(Product.sku)
    return list(db.scalars(stmt).all())


def create_product(db: Session, payload: ProductCreate) -> Product:
    """Create and persist a new product.

    Args:
        db: Active SQLAlchemy session.
        payload: Validated create payload.

    Returns:
        Product: Newly created product.

    Raises:
        HTTPException: When the SKU already exists.
    """
    product = Product(**payload.model_dump())
    db.add(product)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='SKU already exists',
        ) from exc
    db.refresh(product)
    return product


def get_product(db: Session, product_id: uuid.UUID) -> Product:
    """Return a product by id or raise 404.

    Args:
        db: Active SQLAlchemy session.
        product_id: Product identifier.

    Returns:
        Product: Matching product.
    """
    return _get_product_or_404(db, product_id)


def replace_product(
    db: Session,
    product_id: uuid.UUID,
    payload: ProductReplace,
) -> Product:
    """Replace all editable fields of a product.

    Args:
        db: Active SQLAlchemy session.
        product_id: Product identifier.
        payload: Full replacement payload.

    Returns:
        Product: Updated product.

    Raises:
        HTTPException: When the product is missing or SKU conflicts.
    """
    product = _get_product_or_404(db, product_id)
    data = payload.model_dump()
    for key, value in data.items():
        setattr(product, key, value)
    product.updated_at = utc_now()
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='SKU already exists',
        ) from exc
    db.refresh(product)
    return product


def update_product(
    db: Session,
    product_id: uuid.UUID,
    payload: ProductUpdate,
) -> Product:
    """Apply a partial update to a product.

    Args:
        db: Active SQLAlchemy session.
        product_id: Product identifier.
        payload: Partial update payload.

    Returns:
        Product: Updated product.
    """
    product = _get_product_or_404(db, product_id)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(product, key, value)
    product.updated_at = utc_now()
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: uuid.UUID) -> None:
    """Delete a product by id.

    Args:
        db: Active SQLAlchemy session.
        product_id: Product identifier.
    """
    product = _get_product_or_404(db, product_id)
    db.delete(product)
    db.commit()


def adjust_stock(
    db: Session,
    product_id: uuid.UUID,
    payload: StockAdjust,
) -> Product:
    """Adjust product stock by a delta value.

    Args:
        db: Active SQLAlchemy session.
        product_id: Product identifier.
        payload: Stock delta and reason.

    Returns:
        Product: Product with updated quantity.

    Raises:
        HTTPException: When resulting stock would be negative.
    """
    product = _get_product_or_404(db, product_id)
    new_qty = product.quantity + payload.delta
    if new_qty < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Stock cannot be negative',
        )
    product.quantity = new_qty
    product.updated_at = utc_now()
    db.commit()
    db.refresh(product)
    return product


def set_image_filename(db: Session, sku: str, filename: str) -> Product:
    """Attach an image filename to a product identified by SKU.

    Args:
        db: Active SQLAlchemy session.
        sku: Product SKU.
        filename: Stored image file name.

    Returns:
        Product: Product with updated image reference.

    Raises:
        HTTPException: When the SKU is not found.
    """
    product = get_by_sku(db, sku)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product SKU not found',
        )
    product.image_filename = filename
    product.updated_at = utc_now()
    db.commit()
    db.refresh(product)
    return product


def all_products_as_dicts(db: Session) -> list[dict[str, object]]:
    """Return all products as dictionaries for export jobs.

    Args:
        db: Active SQLAlchemy session.

    Returns:
        list[dict[str, object]]: Serializable product rows.
    """
    products = list(db.scalars(select(Product).order_by(Product.sku)).all())
    rows: list[dict[str, object]] = []
    for product in products:
        rows.append(
            {
                'id': str(product.id),
                'sku': product.sku,
                'name': product.name,
                'description': product.description,
                'quantity': product.quantity,
                'unit_price': product.unit_price,
                'category': product.category,
                'is_active': product.is_active,
                'image_filename': product.image_filename,
                'created_at': product.created_at.isoformat(),
                'updated_at': product.updated_at.isoformat(),
            }
        )
    return rows
