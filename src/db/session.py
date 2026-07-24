"""SQLAlchemy engine and session dependency helpers."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={'check_same_thread': False},
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and close it afterwards.

    Yields:
        Session: Active SQLAlchemy session.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        print(f'Se genero un error {e}')
        raise
    else:
        print('funcionó bien')
    finally:
        print('Cerro de forma segura la base de datos')
        db.close()
