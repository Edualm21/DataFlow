from src.adapters.converters.csv_to_json import CsvToJsonStrategy
from src.adapters.converters.csv_to_xlsx import CsvToXlsxStrategy
from src.adapters.converters.json_to_csv import JsonToCsvStrategy
from src.adapters.converters.json_to_xlsx import JsonToXlsxStrategy
from src.adapters.converters.xlsx_to_csv import XlsxToCsvStrategy
from src.adapters.converters.xlsx_to_json import XlsxToJsonStrategy
from src.adapters.parsers.parser_factory import ParserFactory
from src.adapters.repositories.in_memory_repo import (
    InMemoryFileRepository,
    InMemoryJobRepository,
)
from src.domain.interfaces.conversion_strategy import ConversionStrategy
from src.use_cases.batch_process import BatchProcessUseCase
from src.use_cases.convert_file import ConvertFileUseCase
from src.use_cases.generate_report import GenerateReportUseCase
from src.use_cases.search_data import SearchDataUseCase
from src.use_cases.upload_file import UploadFileUseCase


class Container:
    """DI Container — monta e fornece todas as dependências da aplicação."""

    def __init__(self) -> None:
        self.file_repository = InMemoryFileRepository()
        self.job_repository = InMemoryJobRepository()
        self.parsers = ParserFactory.get_all()
        self.strategies = self._build_strategies()

    def _build_strategies(self) -> dict[tuple[str, str], ConversionStrategy]:
        all_strategies: list[ConversionStrategy] = [
            CsvToJsonStrategy(),
            JsonToCsvStrategy(),
            CsvToXlsxStrategy(),
            XlsxToCsvStrategy(),
            XlsxToJsonStrategy(),
            JsonToXlsxStrategy(),
        ]
        return {(s.source_format, s.target_format): s for s in all_strategies}

    @property
    def upload_file(self) -> UploadFileUseCase:
        return UploadFileUseCase(self.file_repository)

    @property
    def convert_file(self) -> ConvertFileUseCase:
        return ConvertFileUseCase(self.file_repository, self.job_repository, self.strategies)

    @property
    def generate_report(self) -> GenerateReportUseCase:
        return GenerateReportUseCase(self.file_repository, self.parsers)

    @property
    def search_data(self) -> SearchDataUseCase:
        return SearchDataUseCase(self.file_repository, self.parsers)

    @property
    def batch_process(self) -> BatchProcessUseCase:
        return BatchProcessUseCase(
            self.file_repository, self.job_repository, self.strategies
        )


container = Container()
