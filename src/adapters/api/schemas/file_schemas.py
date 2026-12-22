from datetime import datetime

from pydantic import BaseModel, Field


class FileUploadResponse(BaseModel):
    id: str
    filename: str
    format: str
    size_bytes: int
    status: str
    created_at: datetime


class FileDetailResponse(BaseModel):
    id: str
    filename: str
    format: str
    size_bytes: int
    status: str
    storage_path: str
    row_count: int | None
    column_count: int | None
    created_at: datetime


class FileListResponse(BaseModel):
    files: list[FileDetailResponse]
    total: int


class ConvertRequest(BaseModel):
    target_format: str = Field(..., description="Formato destino: csv, json ou xlsx")


class BatchProcessRequest(BaseModel):
    file_ids: list[str] = Field(..., description="Lista de IDs dos arquivos")
    target_format: str = Field(..., description="Formato destino: csv, json ou xlsx")


class SearchRequest(BaseModel):
    column: str | None = Field(None, description="Coluna para filtrar")
    value: str | None = Field(None, description="Valor para buscar")
    limit: int = Field(100, ge=1, le=10000)
    offset: int = Field(0, ge=0)
