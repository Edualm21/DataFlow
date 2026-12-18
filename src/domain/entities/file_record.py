from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from src.domain.value_objects.file_format import FileFormat
from src.domain.value_objects.job_status import JobStatus


@dataclass
class FileRecord:
    filename: str
    format: FileFormat
    size_bytes: int
    id: str = field(default_factory=lambda: str(uuid4()))
    status: JobStatus = JobStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    storage_path: str = ""
    row_count: int | None = None
    column_count: int | None = None

    def mark_processed(self, row_count: int, column_count: int) -> None:
        self.status = JobStatus.COMPLETED
        self.row_count = row_count
        self.column_count = column_count

    def mark_failed(self) -> None:
        self.status = JobStatus.FAILED

    def mark_processing(self) -> None:
        self.status = JobStatus.PROCESSING
