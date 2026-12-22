from datetime import datetime

from pydantic import BaseModel


class JobResponse(BaseModel):
    id: str
    file_id: str
    job_type: str
    status: str
    source_format: str | None
    target_format: str | None
    created_at: datetime
    completed_at: datetime | None
    error_message: str | None
    result_path: str | None
