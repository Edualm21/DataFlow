from src.infrastructure.container import container
from src.use_cases.batch_process import BatchProcessUseCase
from src.use_cases.convert_file import ConvertFileUseCase
from src.use_cases.generate_report import GenerateReportUseCase
from src.use_cases.search_data import SearchDataUseCase
from src.use_cases.upload_file import UploadFileUseCase


def get_upload_use_case() -> UploadFileUseCase:
    return container.upload_file


def get_convert_use_case() -> ConvertFileUseCase:
    return container.convert_file


def get_report_use_case() -> GenerateReportUseCase:
    return container.generate_report


def get_search_use_case() -> SearchDataUseCase:
    return container.search_data


def get_batch_use_case() -> BatchProcessUseCase:
    return container.batch_process
