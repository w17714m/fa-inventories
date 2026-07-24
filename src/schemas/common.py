"""Shared Pydantic response schemas."""

from pydantic import BaseModel, Field


class MessageOut(BaseModel):
    """Generic message payload."""

    message: str = Field(default='ok')


class ErrorOut(BaseModel):
    """Error detail payload."""

    detail: str


class UploadResult(BaseModel):
    """Result returned after uploading a product image."""

    sku: str
    file_name: str
    notes: str | None
    message: str = Field(default='Image Uploaded')
