"""ORM models package."""

from .product import Product, utc_now

__all__ = [
    'Product',
    'utc_now',
]
