from src.domain.entities.report import ColumnStats, Report
from src.domain.exceptions import FileNotFoundError
from src.domain.interfaces.file_parser import FileParser
from src.domain.interfaces.file_repository import FileRepository
from src.infrastructure.decorators import log_execution_time


class GenerateReportUseCase:
    """Caso de uso: geração de relatório estatístico de um arquivo."""

    def __init__(
        self,
        file_repository: FileRepository,
        parsers: dict[str, FileParser],
    ) -> None:
        self._file_repository = file_repository
        self._parsers = parsers

    @log_execution_time
    def execute(self, file_id: str) -> Report:
        file_record = self._file_repository.get_by_id(file_id)
        if file_record is None:
            raise FileNotFoundError(file_id)

        parser = self._parsers.get(file_record.format.value)
        if parser is None:
            raise FileNotFoundError(file_id)

        data = parser.parse(file_record.storage_path)

        if not data:
            return Report(
                file_id=file_id,
                row_count=0,
                column_count=0,
                file_size_bytes=file_record.size_bytes,
            )

        headers = list(data[0].keys())
        columns: list[ColumnStats] = []

        for header in headers:
            values = [row.get(header) for row in data]
            non_null = [v for v in values if v is not None and v != ""]
            str_values = [str(v) for v in non_null]

            columns.append(
                ColumnStats(
                    name=header,
                    dtype=_infer_type(non_null),
                    null_count=len(values) - len(non_null),
                    unique_count=len(set(str_values)),
                    min_value=min(str_values) if str_values else None,
                    max_value=max(str_values) if str_values else None,
                )
            )

        report = Report(
            file_id=file_id,
            row_count=len(data),
            column_count=len(headers),
            columns=columns,
            file_size_bytes=file_record.size_bytes,
        )

        file_record.mark_processed(row_count=len(data), column_count=len(headers))
        self._file_repository.update(file_record)

        return report


def _infer_type(values: list) -> str:
    if not values:
        return "empty"
    sample = values[0]
    if isinstance(sample, bool):
        return "boolean"
    if isinstance(sample, int):
        return "integer"
    if isinstance(sample, float):
        return "float"
    if isinstance(sample, str):
        try:
            float(sample)
            return "numeric_string"
        except ValueError:
            return "string"
    return "object"
