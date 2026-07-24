"""Pydantic schemas for inventory product operations."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    """Payload used to create a product."""

    sku: str = Field(min_length=3, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    quantity: int = Field(ge=0, default=0)
    unit_price: float = Field(gt=0)
    category: str = Field(min_length=1, max_length=80)
    is_active: bool = True


class ProductUpdate(BaseModel):
    """Payload used for partial product updates."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    quantity: int | None = Field(default=None, ge=0)
    unit_price: float | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    is_active: bool | None = None


class ProductReplace(BaseModel):
    """Payload used to fully replace a product."""

    pass


class ProductOut(BaseModel):
    """Product representation returned by the API."""

    id: uuid.UUID
    sku: str
    name: str
    description: str | None
    quantity: int
    unit_price: float
    category: str
    is_active: bool
    image_filename: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {'from_attributes': True}


class StockAdjust(BaseModel):
    """Payload used to adjust product stock."""

    delta: int
    reason: str = Field(min_length=1, max_length=255)


class ExportAccepted(BaseModel):
    """Response returned when an export job is accepted."""

    job: str
    file: str
    message: str
