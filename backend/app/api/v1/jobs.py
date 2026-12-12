"""Job management endpoints"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from app.core.job_queue import job_queue
from app.models.job import Job, JobParameters, JobStatus

router = APIRouter()


@router.post("", response_model=Job, status_code=201)
async def create_job(parameters: JobParameters):
    """Create a new 3D generation job"""
    try:
        job = await job_queue.create_job(parameters)
        return job
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=List[Job])
async def list_jobs(
    status: Optional[JobStatus] = Query(None, description="Filter by status")
):
    """List all jobs"""
    return await job_queue.list_jobs(status=status)


@router.get("/{job_id}", response_model=Job)
async def get_job(job_id: str):
    """Get job details"""
    job = await job_queue.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job


@router.delete("/{job_id}")
async def delete_job(job_id: str):
    """Cancel and delete a job"""
    success = await job_queue.delete_job(job_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {"message": "Job deleted successfully"}


@router.post("/{job_id}/cancel")
async def cancel_job(job_id: str):
    """Cancel a running job"""
    success = await job_queue.cancel_job(job_id)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Job cannot be cancelled (not found or already completed)"
        )
    
    return {"message": "Job cancelled successfully"}
