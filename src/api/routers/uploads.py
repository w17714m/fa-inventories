"""Upload endpoints for product images."""

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi import Path as FastApiPath
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from core.config import settings
from db.session import get_db
from schemas.common import UploadResult
from services import inventory_service

router = APIRouter(prefix='/api/uploads', tags=['uploads'])


@router.post(
    '/product-image',
    response_model=UploadResult,
    status_code=status.HTTP_201_CREATED,
)
async def upload_product_image(
    sku: str = Form(..., min_length=3, max_length=64),
    notes: str | None = Form(default=None, max_length=255),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadResult:
    """Upload and attach an image file to a product SKU."""
    if image.filename is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Filename is required',
        )

    suffix = Path(image.filename).suffix.lower()
    if suffix not in settings.allowed_image_extensions:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail='Unsupported image type',
        )

    content = await image.read()
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Empty file',
        )
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='File too large (max 2MB)',
        )

    product = inventory_service.get_by_sku(db, sku)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product SKU not found',
        )

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f'{sku}-{uuid.uuid4().hex}{suffix}'
    target = settings.upload_dir / filename
    target.write_bytes(content)

    inventory_service.set_image_filename(db, sku, filename)
    return UploadResult(sku=sku, file_name=filename, notes=notes)


@router.get(
    '/files/{filename}',
    response_class=FileResponse,
    status_code=status.HTTP_200_OK,
)
def get_uploaded_file(
    filename: str = FastApiPath(..., min_length=1),
) -> FileResponse:
    """Return a previously uploaded file by name."""
    safe_name = Path(filename).name
    target = settings.upload_dir / safe_name
    if not target.exists() or not target.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='File not found',
        )
    return FileResponse(path=target, filename=safe_name)
