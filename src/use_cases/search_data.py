from typing import Any

from src.domain.exceptions import FileNotFoundError
from src.domain.interfaces.file_parser import FileParser
from src.domain.interfaces.file_repository import FileRepository
from src.infrastructure.decorators import log_execution_time


class SearchDataUseCase:
    """Caso de uso: busca e filtro nos dados de um arquivo processado."""

    def __init__(
        self,
        file_repository: FileRepository,
        parsers: dict[str, FileParser],
    ) -> None:
        self._file_repository = file_repository
        self._parsers = parsers

    @log_execution_time
    def execute(
        self,
        file_id: str,
        column: str | None = None,
        value: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        file_record = self._file_repository.get_by_id(file_id)
        if file_record is None:
            raise FileNotFoundError(file_id)

        parser = self._parsers.get(file_record.format.value)
        if parser is None:
            raise FileNotFoundError(file_id)

        data = parser.parse(file_record.storage_path)

        if column and value:
            data = [row for row in data if str(row.get(column, "")).lower() == value.lower()]

        return data[offset : offset + limit]
