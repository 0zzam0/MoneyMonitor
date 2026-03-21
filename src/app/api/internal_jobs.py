from fastapi import APIRouter, HTTPException

from app.core.scheduler import JOB_REGISTRY, run_job

router = APIRouter(prefix="/internal/jobs", tags=["internal"])


@router.post("/run/{job_name}")
def run_known_job(job_name: str) -> dict[str, str]:
    if job_name not in JOB_REGISTRY:
        raise HTTPException(status_code=404, detail="Unknown job")
    return run_job(job_name)
