from fastapi import APIRouter, Depends, HTTPException

from src.adapters.api.schemas.job_schemas import JobResponse
from src.infrastructure.container import container

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/{job_id}/status", response_model=JobResponse)
async def get_job_status(job_id: str) -> JobResponse:
    job = container.job_repository.get_by_id(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job não encontrado: {job_id}")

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
