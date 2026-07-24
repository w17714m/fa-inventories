"""HTML UI routes for the inventory demo."""

import uuid

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from core.config import settings
from db.session import get_db
from schemas.inventory import ProductCreate
from services import inventory_service

router = APIRouter(tags=['ui'])
templates = Jinja2Templates(directory=str(settings.templates_dir))


@router.get('/health', status_code=status.HTTP_200_OK)
def health() -> dict[str, str]:
    """Return a basic health status payload."""
    return {'status': 'ok'}


@router.get('/', response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    """Render the product listing page."""
    products = inventory_service.list_products(
        db,
        q=None,
        category=None,
        min_qty=None,
        max_qty=None,
        is_active=None,
        skip=0,
        limit=200,
    )
    return templates.TemplateResponse(
        request,
        'index.html',
        {
            'products': products,
            'api_key': settings.api_key,
        },
    )


@router.get('/ui/products/new', response_class=HTMLResponse)
def product_new_form(request: Request) -> HTMLResponse:
    """Render the create-product form page."""
    return templates.TemplateResponse(
        request,
        'product_form.html',
        {'api_key': settings.api_key},
    )


@router.post('/ui/products')
def product_create_from_form(
    sku: str = Form(...),
    name: str = Form(...),
    description: str | None = Form(default=None),
    quantity: int = Form(default=0),
    unit_price: float = Form(...),
    category: str = Form(...),
    is_active: bool = Form(default=True),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    """Create a product from HTML form data and redirect home."""
    payload = ProductCreate(
        sku=sku,
        name=name,
        description=description,
        quantity=quantity,
        unit_price=unit_price,
        category=category,
        is_active=is_active,
    )
    inventory_service.create_product(db, payload)
    return RedirectResponse(url='/', status_code=status.HTTP_303_SEE_OTHER)


@router.get('/ui/products/{product_id}', response_class=HTMLResponse)
def product_detail(
    request: Request,
    product_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Render the product detail page."""
    product = inventory_service.get_product(db, product_id)
    return templates.TemplateResponse(
        request,
        'product_detail.html',
        {
            'product': product,
            'api_key': settings.api_key,
        },
    )


@router.get('/ui/upload', response_class=HTMLResponse)
def upload_page(request: Request) -> HTMLResponse:
    """Render the upload demo page."""
    return templates.TemplateResponse(
        request,
        'upload.html',
        {},
    )


@router.get('/ui/ws', response_class=HTMLResponse)
def ws_page(request: Request) -> HTMLResponse:
    """Render the websocket demo page."""
    return templates.TemplateResponse(
        request,
        'ws_demo.html',
        {},
    )
