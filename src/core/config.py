"""Application settings loaded from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for paths, auth, and upload limits.

    Values can be overridden with environment variables or a ``.env`` file.
    """

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    app_title: str = 'Api inventory'
    app_version: str = '1.0.0'
    api_key: str = 'demo_api_key'
    session_cookie_name: str = 'session_id'

    max_upload_bytes: int = 2 * 1024 * 1024
    allowed_extensions: tuple[str, ...] = ('.png', '.jpg', '.jpeg', '.webp')

    src_dir: Path = Path(__file__).resolve().parents[1]
    server_root: Path = Path(__file__).resolve().parents[2]
    web_dir: Path = server_root / 'web'
    data_dir: Path = server_root / 'data'
    templates_dir: Path = web_dir / 'templates'
    static_dir: Path = web_dir / 'static'
    upload_dir: Path = static_dir / 'upload'
    export_dir: Path = static_dir / 'export'
    logs_dir: Path = server_root / 'logs'

    db_path: Path = data_dir / 'inventory.db'

    allowed_image_extensions: list[str] = ['.png', '.jpg', '.jpeg', '.webp']

    @property
    def database_url(self) -> str:
        """Build the SQLAlchemy SQLite database URL.

        Returns:
            str: SQLAlchemy connection string for SQLite.
        """
        return f'sqlite:///{self.db_path.as_posix()}'


settings = Settings()
