from typing import Protocol

from src.domain.entities.processing_job import ProcessingJob


class JobRepository(Protocol):
    """Interface de persistência de jobs de processamento."""

    def save(self, job: ProcessingJob) -> None: ...

    def get_by_id(self, job_id: str) -> ProcessingJob | None: ...

    def list_by_file(self, file_id: str) -> list[ProcessingJob]: ...

    def update(self, job: ProcessingJob) -> None: ...
