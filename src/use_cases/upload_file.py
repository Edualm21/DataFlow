from pathlib import Path

from src.domain.entities.file_record import FileRecord
from src.domain.exceptions import FileValidationError
from src.domain.interfaces.file_repository import FileRepository
from src.domain.value_objects.file_format import FileFormat
from src.infrastructure.config import settings
from src.infrastructure.decorators import log_execution_time, validate_file_format


class UploadFileUseCase:
    """Caso de uso: upload e registro de arquivo."""

    def __init__(self, file_repository: FileRepository) -> None:
        self._file_repository = file_repository

    @log_execution_time
    @validate_file_format(allowed=["csv", "json", "xlsx"])
    def execute(self, filename: str, content: bytes, file_format: str) -> FileRecord:
        fmt = FileFormat.from_extension(file_format)

        if len(content) == 0:
            raise FileValidationError(filename, "Arquivo vazio")

        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if len(content) > max_bytes:
            raise FileValidationError(filename, f"Excede limite de {settings.MAX_UPLOAD_SIZE_MB}MB")

        file_record = FileRecord(
            filename=filename,
            format=fmt,
            size_bytes=len(content),
        )

        storage_path = settings.UPLOAD_DIR / file_record.id / filename
        storage_path.parent.mkdir(parents=True, exist_ok=True)
        storage_path.write_bytes(content)
        file_record.storage_path = str(storage_path)

        self._file_repository.save(file_record)
        return file_record
