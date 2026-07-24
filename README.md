# proyecto-uv

Inventory API Demo en **FastAPI** con **uv**, orientada a buenas prácticas (capas, schemas Pydantic, SQLAlchemy, tests y cobertura).

Incluye:

- API REST de inventario (`/api/inventory`)
- Subida de imágenes (`/api/uploads`)
- WebSocket de eventos (`/ws/inventory`)
- UI HTML mínima con Jinja2
- Tests con pytest + cobertura mínima del 85%
- Lint con Ruff y documentación con Sphinx

## Requisitos

- Python `>= 3.12`
- [uv](https://github.com/astral-sh/uv)

## Instalación

```bash
uv sync --group dev
```

## Comandos

Todos los tasks se ejecutan con `uv run task <nombre>`:

| Comando | Descripción |
|---|---|
| `uv run task run` | Arranca la API en modo desarrollo (FastAPI) |
| `uv run task test` | Ejecuta la suite de tests |
| `uv run task cov` | Tests + reporte de cobertura (mínimo 85%) |
| `uv run task ruff` | Lint con Ruff |
| `uv run task ruff-fix` | Lint y aplica correcciones automáticas |
| `uv run task docs` | Genera la documentación Sphinx en HTML |

### Equivalentes directos

```bash
uv run fastapi dev src/runner.py
uv run pytest
uv run pytest --cov=src --cov-report=term-missing --cov-report=html --cov-fail-under=85
uv run ruff check
uv run ruff check --fix
uv run sphinx-build -b html docs/source docs/build/html
```

## Uso rápido

1. Instalar dependencias:

```bash
uv sync --group dev
```

2. Levantar el servidor:

```bash
uv run task run
```

3. Abrir:

- API / UI: `http://127.0.0.1:8000`
- Docs interactivas: `http://127.0.0.1:8000/docs`

API key por defecto (header `X-API-Key`): `demo_api_key`

## Documentación Sphinx

```bash
uv run task docs
```


