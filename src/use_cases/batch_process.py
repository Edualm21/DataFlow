from concurrent.futures import ThreadPoolExecutor
from typing import Any

from src.domain.entities.processing_job import ProcessingJob
from src.domain.interfaces.conversion_strategy import ConversionStrategy
from src.domain.interfaces.file_repository import FileRepository
from src.domain.interfaces.job_repository import JobRepository
from src.domain.value_objects.file_format import FileFormat
from src.infrastructure.config import settings
from src.infrastructure.decorators import log_execution_time
from src.infrastructure.generators import batch_rows


class BatchProcessUseCase:
    """Caso de uso: processamento em batch de múltiplos arquivos com paralelismo."""

    def __init__(
        self,
        file_repository: FileRepository,
        job_repository: JobRepository,
        strategies: dict[tuple[str, str], ConversionStrategy],
        max_workers: int = 4,
    ) -> None:
        self._file_repository = file_repository
        self._job_repository = job_repository
        self._strategies = strategies
        self._max_workers = max_workers

    @log_execution_time
    def execute(self, file_ids: list[str], target_format: str) -> list[ProcessingJob]:
        target_fmt = FileFormat.from_extension(target_format)
        jobs: list[ProcessingJob] = []

        for batch in batch_rows(file_ids, size=10):
            with ThreadPoolExecutor(max_workers=self._max_workers) as executor:
                futures = [
                    executor.submit(self._process_single, fid, target_fmt)
                    for fid in batch
                ]
                for future in futures:
                    jobs.append(future.result())

        return jobs

    def _process_single(self, file_id: str, target_fmt: FileFormat) -> ProcessingJob:
        file_record = self._file_repository.get_by_id(file_id)
        if file_record is None:
            job = ProcessingJob(file_id=file_id, job_type="conversion")
            job.fail(f"Arquivo não encontrado: {file_id}")
            return job

        source_fmt = file_record.format
        strategy_key = (source_fmt.value, target_fmt.value)
        strategy = self._strategies.get(strategy_key)

        job = ProcessingJob(
            file_id=file_id,
            job_type="conversion",
            source_format=source_fmt,
            target_format=target_fmt,
        )
        self._job_repository.save(job)
        job.start()
        self._job_repository.update(job)

        if strategy is None:
            job.fail(f"Conversão {source_fmt.value} → {target_fmt.value} não suportada")
            self._job_repository.update(job)
            return job

        try:
            output_dir = settings.UPLOAD_DIR / file_record.id
            output_path = str(output_dir / f"converted.{target_fmt.value}")
            strategy.convert(file_record.storage_path, output_path)
            job.complete(result_path=output_path)
        except Exception as e:
            job.fail(str(e))
        finally:
            self._job_repository.update(job)

        return job
