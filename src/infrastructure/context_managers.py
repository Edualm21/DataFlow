import os
import tempfile
from pathlib import Path


class TempFileHandler:
    """Gerenciador de contexto que cria um arquivo temporário e o limpa automaticamente."""

    def __init__(self, suffix: str = ".tmp", directory: str | None = None) -> None:
        self._suffix = suffix
        self._directory = directory
        self._path: str = ""

    def __enter__(self) -> str:
        fd, self._path = tempfile.mkstemp(suffix=self._suffix, dir=self._directory)
        os.close(fd)
        return self._path

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore[no-untyped-def]
        if self._path and Path(self._path).exists():
            os.unlink(self._path)


class DatabaseTransaction:
    """Gerenciador de contexto para transações atômicas (commit/rollback)."""

    def __init__(self, connection: object) -> None:
        self._connection = connection

    def __enter__(self) -> object:
        return self._connection

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore[no-untyped-def]
        if exc_type is not None:
            if hasattr(self._connection, "rollback"):
                self._connection.rollback()  # type: ignore[union-attr]
        else:
            if hasattr(self._connection, "commit"):
                self._connection.commit()  # type: ignore[union-attr]
