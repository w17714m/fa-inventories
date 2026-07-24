"""FastAPI dependency helpers for auth and session cookies."""

from fastapi import Cookie, Header, HTTPException, status

from core.config import settings


def require_api_key(
    x_api_key: str | None = Header(default=None, alias='X-API-Key'),
) -> str:
    """Validate the API key header and return it when valid.

    Args:
        x_api_key: Value of the ``X-API-Key`` request header.

    Returns:
        str: The validated API key.

    Raises:
        HTTPException: When the key is missing or invalid.
    """
    if x_api_key is None or x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid or missing API key',
        )
    return x_api_key


def read_session_id(
    session_id: str | None = Cookie(default=None, alias='session_id'),
) -> str | None:
    """Read the optional session cookie value.

    Args:
        session_id: Value of the ``session_id`` cookie.

    Returns:
        str | None: Session identifier when present.
    """
    return session_id
