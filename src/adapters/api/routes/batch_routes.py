from fastapi import APIRouter, BackgroundTasks, Depends

from src.adapters.api.dependencies import get_batch_use_case
from src.adapters.api.schemas.file_schemas import BatchProcessRequest
from src.adapters.api.schemas.job_schemas import JobResponse
from src.use_cases.batch_process import BatchProcessUseCase

router = APIRouter(prefix="/files", tags=["Batch"])

_batch_results: dict[str, list[JobResponse]] = {}


@router.post("/batch-process", status_code=202)
async def batch_process(
    request: BatchProcessRequest,
    background_tasks: BackgroundTasks,
    use_case: BatchProcessUseCase = Depends(get_batch_use_case),
) -> dict:
    from uuid import uuid4

    batch_id = str(uuid4())

    def run_batch() -> None:
        jobs = use_case.execute(request.file_ids, request.target_format)
        _batch_results[batch_id] = [
            JobResponse(
                id=j.id,
                file_id=j.file_id,
                job_type=j.job_type,
                status=j.status.value,
                source_format=j.source_format.value if j.source_format else None,
                target_format=j.target_format.value if j.target_format else None,
                created_at=j.created_at,
                completed_at=j.completed_at,
                error_message=j.error_message,
                result_path=j.result_path,
            )
            for j in jobs
        ]

    background_tasks.add_task(run_batch)

    return {"batch_id": batch_id, "status": "processing", "total_files": len(request.file_ids)}


@router.get("/batch-process/{batch_id}")
async def get_batch_status(batch_id: str) -> dict:
    results = _batch_results.get(batch_id)
    if results is None:
        return {"batch_id": batch_id, "status": "processing"}
    return {"batch_id": batch_id, "status": "completed", "results": results}
