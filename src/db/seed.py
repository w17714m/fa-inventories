"""Database seed helpers for initial inventory data."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.product import Product


def seed_if_empty(db: Session) -> None:
    """Insert sample products when the products table is empty.

    Args:
        db: Active SQLAlchemy session.
    """
    count = db.scalar(select(func.count()).select_from(Product))
    if count and count > 0:
        return

    products = [
        Product(
            sku='SKU-0001',
            name='Teclado',
            description='description teclado',
            quantity=10,
            unit_price=1000.0,
            category='peripherals',
            is_active=True,
        ),
        Product(
            sku='SKU-0002',
            name='Mouse',
            description='description Mouse',
            quantity=10,
            unit_price=1000.0,
            category='peripherals',
            is_active=True,
        ),
        Product(
            sku='SKU-0003',
            name='Monitor',
            description='description Monitor',
            quantity=10,
            unit_price=1000.0,
            category='peripherals',
            is_active=True,
        ),
        Product(
            sku='SKU-0004',
            name='Web Camera',
            description='description Web Camera',
            quantity=10,
            unit_price=1000.0,
            category='peripherals',
            is_active=True,
        ),
    ]
    db.add_all(products)
    db.commit()
