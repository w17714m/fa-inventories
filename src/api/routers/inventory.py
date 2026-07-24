"""REST endpoints for inventory product management."""

import uuid
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Body,
    Depends,
    Path,
    Query,
    Response,
    status,
)
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from api.deps import read_session_id, require_api_key
from db.session import get_db
from schemas.common import MessageOut
from schemas.inventory import (
    ExportAccepted,
    ProductCreate,
    ProductOut,
    ProductReplace,
    ProductUpdate,
    StockAdjust,
)
from services import background_jobs, inventory_service

router = APIRouter(prefix='/api/inventory', tags=['inventory'])


@router.get(
    '/products',
    response_model=list[ProductOut],
    status_code=status.HTTP_200_OK,
)
def list_products(
    q: str | None = Query(default=None, min_length=1),
    category: str | None = Query(default=None),
    min_qty: int | None = Query(default=None, ge=0),
    max_qty: int | None = Query(default=None, ge=0),
    is_active: bool | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[ProductOut]:
    """List products with optional filters and pagination."""
    products = inventory_service.list_products(
        db,
        q=q,
        category=category,
        min_qty=min_qty,
        max_qty=max_qty,
        is_active=is_active,
        skip=skip,
        limit=limit,
    )
    return [ProductOut.model_validate(item) for item in products]


@router.get(
    '/products/{product_id}',
    response_model=ProductOut,
    status_code=status.HTTP_200_OK,
)
def get_product(
    product_id: uuid.UUID = Path(...),
    db: Session = Depends(get_db),
) -> ProductOut:
    """Return a single product by id."""
    product = inventory_service.get_product(db, product_id)
    return ProductOut.model_validate(product)


@router.post(
    '/products',
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    payload: ProductCreate = Body(...),
    _: str = Depends(require_api_key),
    session_id: str | None = Depends(read_session_id),
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Create a product and echo the session cookie status."""
    product = inventory_service.create_product(db, payload)
    body = ProductOut.model_validate(product).model_dump(mode='json')
    headers = {}
    if session_id:
        headers['X-Session-Seen'] = session_id
    else:
        headers['X-Session-Seen'] = 'missing'
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=body,
        headers=headers,
    )


@router.put(
    '/products/{product_id}',
    response_model=ProductOut,
    status_code=status.HTTP_200_OK,
)
def replace_product(
    product_id: uuid.UUID = Path(...),
    payload: ProductReplace = Body(...),
    _: str = Depends(require_api_key),
    db: Session = Depends(get_db),
) -> ProductOut:
    """Fully replace a product by id."""
    product = inventory_service.replace_product(db, product_id, payload)
    return ProductOut.model_validate(product)


@router.patch(
    '/products/{product_id}',
    response_model=ProductOut,
    status_code=status.HTTP_200_OK,
)
def update_product(
    product_id: uuid.UUID = Path(...),
    payload: ProductUpdate = Body(...),
    _: str = Depends(require_api_key),
    db: Session = Depends(get_db),
) -> ProductOut:
    """Partially update a product by id."""
    product = inventory_service.update_product(db, product_id, payload)
    return ProductOut.model_validate(product)


@router.delete(
    '/products/{product_id}',
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_product(
    product_id: uuid.UUID = Path(...),
    _: str = Depends(require_api_key),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a product by id."""
    inventory_service.delete_product(db, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    '/products/{product_id}/adjust-stock',
    response_model=ProductOut,
    status_code=status.HTTP_202_ACCEPTED,
)
async def adjust_stock(
    background_tasks: BackgroundTasks,
    product_id: uuid.UUID = Path(...),
    payload: StockAdjust = Body(...),
    _: str = Depends(require_api_key),
    db: Session = Depends(get_db),
) -> ProductOut:
    """Adjust stock and schedule a background notification."""
    product = inventory_service.adjust_stock(db, product_id, payload)
    background_tasks.add_task(
        background_jobs.notify_stock_changed,
        product.id,
        product.sku,
        product.quantity,
        payload.reason,
    )
    return ProductOut.model_validate(product)


@router.get(
    '/export',
    response_model=ExportAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
def export_products(
    background_tasks: BackgroundTasks,
    _: str = Depends(require_api_key),
    db: Session = Depends(get_db),
) -> ExportAccepted:
    """Schedule a CSV export of all products."""
    rows = inventory_service.all_products_as_dicts(db)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
    filename = f'products-{stamp}.csv'
    background_tasks.add_task(background_jobs.export_products_csv, rows, filename)
    return ExportAccepted(
        job='export',
        file=filename,
        message='Export scheduled',
    )


@router.get(
    '/health-message',
    response_class=JSONResponse,
    status_code=status.HTTP_200_OK,
)
def health_message() -> JSONResponse:
    """Return a simple inventory health message."""
    payload = MessageOut(message='inventory-ok').model_dump()
    return JSONResponse(
        content=payload,
        headers={'X-Inventory-Health': 'ok'},
    )
