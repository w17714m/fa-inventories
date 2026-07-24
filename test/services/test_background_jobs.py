"""Unit tests for background inventory jobs."""

import uuid
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from services import background_jobs


@pytest.mark.unit
def test_append_inventory_log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Append writes the provided line into the inventory log."""
    monkeypatch.setattr(background_jobs.settings, 'logs_dir', tmp_path)
    background_jobs.append_inventory_log('hello-log')
    content = (tmp_path / 'inventory.log').read_text(encoding='utf-8')
    assert 'hello-log' in content


@pytest.mark.unit
@pytest.mark.asyncio
async def test_notify_stock_changed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """notify_stock_changed logs and broadcasts the event."""
    monkeypatch.setattr(background_jobs.settings, 'logs_dir', tmp_path)
    with patch.object(
        background_jobs.hub,
        'broadcast',
        new_callable=AsyncMock,
    ) as broadcast:
        await background_jobs.notify_stock_changed(
            uuid.uuid4(),
            'SKU-1',
            5,
            'sale',
        )
        broadcast.assert_awaited_once()
    assert (tmp_path / 'inventory.log').exists()


@pytest.mark.unit
def test_export_products_csv_and_json(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Export helpers create CSV/JSON files and append a log line."""
    monkeypatch.setattr(background_jobs.settings, 'export_dir', tmp_path)
    monkeypatch.setattr(background_jobs.settings, 'logs_dir', tmp_path)
    rows = [
        {
            'id': '1',
            'sku': 'SKU-1',
            'name': 'Item',
            'description': None,
            'quantity': 1,
            'unit_price': 10.0,
            'category': 'cat',
            'is_active': True,
            'image_filename': None,
            'created_at': '2026-01-01T00:00:00+00:00',
            'updated_at': '2026-01-01T00:00:00+00:00',
        }
    ]
    csv_path = background_jobs.export_products_csv(rows, 'products.csv')
    json_path = background_jobs.export_products_json(rows, 'products.json')
    assert csv_path.exists()
    assert json_path.exists()
    assert 'SKU-1' in csv_path.read_text(encoding='utf-8')
    assert 'SKU-1' in json_path.read_text(encoding='utf-8')
