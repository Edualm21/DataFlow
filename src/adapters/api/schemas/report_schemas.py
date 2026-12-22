from datetime import datetime

from pydantic import BaseModel


class ColumnStatsResponse(BaseModel):
    name: str
    dtype: str
    null_count: int
    unique_count: int
    min_value: str | None
    max_value: str | None


class ReportResponse(BaseModel):
    file_id: str
    row_count: int
    column_count: int
    columns: list[ColumnStatsResponse]
    file_size_bytes: int
    created_at: datetime
