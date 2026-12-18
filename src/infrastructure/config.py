import os
from pathlib import Path


class Settings:
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    UPLOAD_DIR: Path = Path(os.getenv("UPLOAD_DIR", "uploads"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///dataflow.db")
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "50"))

    def __init__(self) -> None:
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
