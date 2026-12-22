from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from src.adapters.api.dependencies import (
    get_convert_use_case,
    get_report_use_case,
    get_search_use_case,
    get_upload_use_case,
)
from src.adapters.api.schemas.file_schemas import (
    ConvertRequest,
    FileDetailResponse,
    FileListResponse,
    FileUploadResponse,
    SearchRequest,
)
from src.adapters.api.schemas.job_schemas import JobResponse
from src.adapters.api.schemas.report_schemas import ColumnStatsResponse, ReportResponse
from src.domain.exceptions import (
    ConversionError,
    DomainError,
    FileNotFoundError,
    FileValidationError,
    UnsupportedFormatError,
)
from src.infrastructure.container import container
from src.use_cases.convert_file import ConvertFileUseCase
from src.use_cases.generate_report import GenerateReportUseCase
from src.use_cases.search_data import SearchDataUseCase
from src.use_cases.upload_file import UploadFileUseCase

router = APIRouter(prefix="/files", tags=["Arquivos"])


@router.post("/upload", response_model=FileUploadResponse, status_code=201)
async def upload_file(
    file: UploadFile,
    use_case: UploadFileUseCase = Depends(get_upload_use_case),
) -> FileUploadResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Nome do arquivo é obrigatório")

    extension = Path(file.filename).suffix.lstrip(".")
    content = await file.read()

    try:
        record = use_case.execute(
            filename=file.filename,
            content=content,
            file_format=extension,
        )
    except (FileValidationError, UnsupportedFormatError) as e:
        raise HTTPException(status_code=400, detail=str(e))

    return FileUploadResponse(
        id=record.id,
        filename=record.filename,
        format=record.format.value,
        size_bytes=record.size_bytes,
        status=record.status.value,
        created_at=record.created_at,
    )


@router.get("", response_model=FileListResponse)
async def list_files(
    format: str | None = Query(None, description="Filtrar por formato (csv, json, xlsx)"),
    status: str | None = Query(None, description="Filtrar por status"),
) -> FileListResponse:
    repo = container.file_repository

    if format:
        files = repo.filter_by_format(format)
    elif status:
        files = repo.filter_by_status(status)
    else:
        files = repo.list_all()

    return FileListResponse(
        files=[
            FileDetailResponse(
                id=f.id,
                filename=f.filename,
                format=f.format.value,
                size_bytes=f.size_bytes,
                status=f.status.value,
                storage_path=f.storage_path,
                row_count=f.row_count,
                column_count=f.column_count,
                created_at=f.created_at,
            )
            for f in files
        ],
        total=len(files),
    )


@router.get("/{file_id}", response_model=FileDetailResponse)
async def get_file(file_id: str) -> FileDetailResponse:
    record = container.file_repository.get_by_id(file_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Arquivo não encontrado: {file_id}")

    return FileDetailResponse(
        id=record.id,
        filename=record.filename,
        format=record.format.value,
        size_bytes=record.size_bytes,
        status=record.status.value,
        storage_path=record.storage_path,
        row_count=record.row_count,
        column_count=record.column_count,
        created_at=record.created_at,
    )


@router.post("/{file_id}/convert", response_model=JobResponse)
async def convert_file(
    file_id: str,
    request: ConvertRequest,
    use_case: ConvertFileUseCase = Depends(get_convert_use_case),
) -> JobResponse:
    try:
        job = use_case.execute(file_id, request.target_format)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except (ConversionError, UnsupportedFormatError) as e:
        raise HTTPException(status_code=400, detail=str(e))

    return JobResponse(
        id=job.id,
        file_id=job.file_id,
        job_type=job.job_type,
        status=job.status.value,
        source_format=job.source_format.value if job.source_format else None,
        target_format=job.target_format.value if job.target_format else None,
        created_at=job.created_at,
        completed_at=job.completed_at,
        error_message=job.error_message,
        result_path=job.result_path,
    )


@router.get("/{file_id}/download")
async def download_converted(file_id: str, job_id: str = Query(...)) -> FileResponse:
    job = container.job_repository.get_by_id(job_id)
    if job is None or job.file_id != file_id:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    if not job.result_path or not Path(job.result_path).exists():
        raise HTTPException(status_code=404, detail="Arquivo convertido não disponível")

    return FileResponse(
        path=job.result_path,
        filename=Path(job.result_path).name,
    )


@router.get("/{file_id}/report", response_model=ReportResponse)
async def get_report(
    file_id: str,
    use_case: GenerateReportUseCase = Depends(get_report_use_case),
) -> ReportResponse:
    try:
        report = use_case.execute(file_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return ReportResponse(
        file_id=report.file_id,
        row_count=report.row_count,
        column_count=report.column_count,
        columns=[
            ColumnStatsResponse(
                name=c.name,
                dtype=c.dtype,
                null_count=c.null_count,
                unique_count=c.unique_count,
                min_value=c.min_value,
                max_value=c.max_value,
            )
            for c in report.columns
        ],
        file_size_bytes=report.file_size_bytes,
        created_at=report.created_at,
    )


@router.post("/{file_id}/search")
async def search_data(
    file_id: str,
    request: SearchRequest,
    use_case: SearchDataUseCase = Depends(get_search_use_case),
) -> list[dict]:
    try:
        return use_case.execute(
            file_id=file_id,
            column=request.column,
            value=request.value,
            limit=request.limit,
            offset=request.offset,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
