"""Background jobs for inventory logging and exports."""

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from core.config import settings
from services.ws_hub import hub


def append_inventory_log(line: str) -> None:
    """Append a line to the inventory log file.

    Args:
        line: Text line to append.
    """
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = settings.logs_dir / 'inventory.log'
    datetime.now(timezone.utc).isoformat()
    with log_path.open('a', encoding='utf-8') as handler:
        handler.write(line)


async def notify_stock_changed(
    product_id: UUID,
    sku: str,
    quantity: int,
    reason: str,
) -> None:
    """Log and broadcast a stock change event.

    Args:
        product_id: Product identifier.
        sku: Product SKU.
        quantity: Updated quantity.
        reason: Human-readable adjustment reason.
    """
    append_inventory_log(
        'stock_changed '
        f'product_id={str(product_id)} sku={sku} '
        f'quantity={quantity} reason={reason}'
    )
    await hub.broadcast(
        {
            'type': 'stock_changed',
            'product_id': str(product_id),
            'sku': sku,
            'quantity': quantity,
            'reason': reason,
        }
    )


def export_products_csv(rows: list[dict[str, object]], filename: str) -> Path:
    """Export product rows to a CSV file and return its path.

    Args:
        rows: Product dictionaries to export.
        filename: Target file name inside the export directory.

    Returns:
        Path: Absolute path of the generated CSV file.
    """
    settings.export_dir.mkdir(parents=True, exist_ok=True)
    target = settings.export_dir / filename
    field_names = [
        'id',
        'sku',
        'name',
        'description',
        'quantity',
        'unit_price',
        'category',
        'is_active',
        'image_filename',
        'created_at',
        'updated_at',
    ]
    with target.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, field_names)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    append_inventory_log(f'export_created file={filename} rows={len(rows)}')
    return target


def export_products_json(rows: list[dict[str, object]], filename: str) -> Path:
    """Export product rows to a JSON file and return its path.

    Args:
        rows: Product dictionaries to export.
        filename: Target file name inside the export directory.

    Returns:
        Path: Absolute path of the generated JSON file.
    """
    settings.export_dir.mkdir(parents=True, exist_ok=True)
    json_export = settings.export_dir / filename
    with json_export.open('w', encoding='utf-8') as handler:
        json.dump(rows, handler, indent=2, ensure_ascii=False, default=str)
    append_inventory_log(f'export_created file={filename} rows={len(rows)}')
    return json_export
