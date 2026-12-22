from src.domain.entities.file_record import FileRecord
from src.domain.entities.processing_job import ProcessingJob


class InMemoryFileRepository:
    """Repositório in-memory para FileRecord (LSP — substituível por SQLite)."""

    def __init__(self) -> None:
        self._storage: dict[str, FileRecord] = {}

    def save(self, file_record: FileRecord) -> None:
        self._storage[file_record.id] = file_record

    def get_by_id(self, file_id: str) -> FileRecord | None:
        return self._storage.get(file_id)

    def list_all(self) -> list[FileRecord]:
        return list(self._storage.values())

    def update(self, file_record: FileRecord) -> None:
        self._storage[file_record.id] = file_record

    def delete(self, file_id: str) -> None:
        self._storage.pop(file_id, None)

    def filter_by_format(self, fmt: str) -> list[FileRecord]:
        return [f for f in self._storage.values() if f.format.value == fmt]

    def filter_by_status(self, status: str) -> list[FileRecord]:
        return [f for f in self._storage.values() if f.status.value == status]


class InMemoryJobRepository:
    """Repositório in-memory para ProcessingJob."""

    def __init__(self) -> None:
        self._storage: dict[str, ProcessingJob] = {}

    def save(self, job: ProcessingJob) -> None:
        self._storage[job.id] = job

    def get_by_id(self, job_id: str) -> ProcessingJob | None:
        return self._storage.get(job_id)

    def list_by_file(self, file_id: str) -> list[ProcessingJob]:
        return [j for j in self._storage.values() if j.file_id == file_id]

    def update(self, job: ProcessingJob) -> None:
        self._storage[job.id] = job
