from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from src.domain.value_objects.file_format import FileFormat
from src.domain.value_objects.job_status import JobStatus


@dataclass
class ProcessingJob:
    file_id: str
    job_type: str  # "conversion", "validation", "report"
    id: str = field(default_factory=lambda: str(uuid4()))
    status: JobStatus = JobStatus.PENDING
    source_format: FileFormat | None = None
    target_format: FileFormat | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
    error_message: str | None = None
    result_path: str | None = None

    def start(self) -> None:
        self.status = JobStatus.PROCESSING

    def complete(self, result_path: str | None = None) -> None:
        self.status = JobStatus.COMPLETED
        self.completed_at = datetime.now(timezone.utc)
        self.result_path = result_path

    def fail(self, error_message: str) -> None:
        self.status = JobStatus.FAILED
        self.completed_at = datetime.now(timezone.utc)
        self.error_message = error_message
