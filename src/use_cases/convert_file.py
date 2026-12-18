from src.domain.entities.processing_job import ProcessingJob
from src.domain.exceptions import ConversionError, FileNotFoundError
from src.domain.interfaces.conversion_strategy import ConversionStrategy
from src.domain.interfaces.file_repository import FileRepository
from src.domain.interfaces.job_repository import JobRepository
from src.domain.value_objects.file_format import FileFormat
from src.infrastructure.config import settings
from src.infrastructure.decorators import log_execution_time


class ConvertFileUseCase:
    """Caso de uso: conversão de arquivo entre formatos usando Strategy pattern."""

    def __init__(
        self,
        file_repository: FileRepository,
        job_repository: JobRepository,
        strategies: dict[tuple[str, str], ConversionStrategy],
    ) -> None:
        self._file_repository = file_repository
        self._job_repository = job_repository
        self._strategies = strategies

    @log_execution_time
    def execute(self, file_id: str, target_format: str) -> ProcessingJob:
        file_record = self._file_repository.get_by_id(file_id)
        if file_record is None:
            raise FileNotFoundError(file_id)

        target_fmt = FileFormat.from_extension(target_format)
        source_fmt = file_record.format

        if source_fmt.value == target_fmt.value:
            raise ConversionError(source_fmt.value, target_fmt.value, "Formatos iguais")

        strategy_key = (source_fmt.value, target_fmt.value)
        strategy = self._strategies.get(strategy_key)
        if strategy is None:
            raise ConversionError(
                source_fmt.value, target_fmt.value, "Conversão não suportada"
            )

        job = ProcessingJob(
            file_id=file_id,
            job_type="conversion",
            source_format=source_fmt,
            target_format=target_fmt,
        )
        self._job_repository.save(job)

        job.start()
        self._job_repository.update(job)

        try:
            output_dir = settings.UPLOAD_DIR / file_record.id
            output_filename = f"converted.{target_fmt.value}"
            output_path = str(output_dir / output_filename)

            strategy.convert(file_record.storage_path, output_path)

            job.complete(result_path=output_path)
        except Exception as e:
            job.fail(str(e))
            raise ConversionError(source_fmt.value, target_fmt.value, str(e))
        finally:
            self._job_repository.update(job)

        return job
