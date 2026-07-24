"""Tests for upload API router endpoints."""

from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.routers import uploads
from schemas.inventory import ProductCreate
from services import inventory_service


class _FakeUpload:
    """Minimal upload stub for direct endpoint calls."""

    def __init__(self, filename: str | None, content: bytes = b'data') -> None:
        self.filename = filename
        self._content = content

    async def read(self) -> bytes:
        """Return fake file bytes."""
        return self._content


@pytest.mark.api
def test_upload_product_image_ok(
    client: TestClient,
    db_session: Session,
    product_create: ProductCreate,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Upload a valid image and attach it to an existing SKU."""
    inventory_service.create_product(db_session, product_create)
    monkeypatch.setattr('api.routers.uploads.settings.upload_dir', tmp_path)

    response = client.post(
        '/api/uploads/product-image',
        data={'sku': 'SKU-100', 'notes': 'front'},
        files={'image': ('photo.png', BytesIO(b'image-bytes'), 'image/png')},
    )
    assert response.status_code == 201
    body = response.json()
    assert body['sku'] == 'SKU-100'
    assert body['file_name'].endswith('.png')
    assert (tmp_path / body['file_name']).exists()


@pytest.mark.api
def test_upload_product_image_validation_errors(
    client: TestClient,
    db_session: Session,
    product_create: ProductCreate,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Cover unsupported type, empty file, missing SKU and oversized file."""
    inventory_service.create_product(db_session, product_create)
    monkeypatch.setattr('api.routers.uploads.settings.upload_dir', tmp_path)
    monkeypatch.setattr('api.routers.uploads.settings.max_upload_bytes', 10)

    unsupported = client.post(
        '/api/uploads/product-image',
        data={'sku': 'SKU-100'},
        files={'image': ('photo.gif', BytesIO(b'gif'), 'image/gif')},
    )
    assert unsupported.status_code == 415

    empty = client.post(
        '/api/uploads/product-image',
        data={'sku': 'SKU-100'},
        files={'image': ('photo.png', BytesIO(b''), 'image/png')},
    )
    assert empty.status_code == 400

    missing = client.post(
        '/api/uploads/product-image',
        data={'sku': 'SKU-404'},
        files={'image': ('photo.png', BytesIO(b'abc'), 'image/png')},
    )
    assert missing.status_code == 404

    too_large = client.post(
        '/api/uploads/product-image',
        data={'sku': 'SKU-100'},
        files={
            'image': (
                'photo.png',
                BytesIO(b'0123456789ABCDEF'),
                'image/png',
            )
        },
    )
    assert too_large.status_code == 400


@pytest.mark.api
@pytest.mark.asyncio
async def test_upload_filename_required() -> None:
    """Upload without filename returns HTTP 400."""
    with pytest.raises(HTTPException) as exc:
        await uploads.upload_product_image(
            sku='SKU-100',
            notes=None,
            image=_FakeUpload(None),  # type: ignore[arg-type]
            db=MagicMock(),
        )
    assert exc.value.status_code == 400
    assert exc.value.detail == 'Filename is required'


@pytest.mark.api
def test_get_uploaded_file(
    client: TestClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Serve an uploaded file and return 404 when missing."""
    monkeypatch.setattr('api.routers.uploads.settings.upload_dir', tmp_path)
    target = tmp_path / 'demo.png'
    target.write_bytes(b'png-data')

    ok = client.get('/api/uploads/files/demo.png')
    assert ok.status_code == 200
    assert ok.content == b'png-data'

    missing = client.get('/api/uploads/files/missing.png')
    assert missing.status_code == 404
