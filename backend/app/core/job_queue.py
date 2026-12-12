"""Job queue management with memory cleanup hooks"""

import asyncio
from typing import Dict, List, Optional, Callable
from datetime import datetime
from loguru import logger

from app.models.job import Job, JobStatus, JobParameters
from app.engines import get_engine
from app.core.memory_manager import memory_manager


# Job status transition hooks
JobStatusHook = Callable[[Job], None]


class JobQueue:
    """In-memory job queue manager with stage tracking and memory cleanup"""
    
    def __init__(self, max_concurrent: int = 2):
        self.jobs: Dict[str, Job] = {}
        self.max_concurrent = max_concurrent
        self.running_jobs: set = set()
        self._lock = asyncio.Lock()
        self._status_hooks: Dict[JobStatus, List[JobStatusHook]] = {}
    
    def register_status_hook(self, status: JobStatus, hook: JobStatusHook):
        """Register a hook to be called when a job enters a specific status"""
        if status not in self._status_hooks:
            self._status_hooks[status] = []
        self._status_hooks[status].append(hook)
    
    async def _trigger_status_hooks(self, job: Job):
        """Trigger all hooks for the current job status"""
        if job.status in self._status_hooks:
            for hook in self._status_hooks[job.status]:
                try:
                    hook(job)
                except Exception as e:
                    logger.error(f"Status hook error for {job.status}: {e}")
    
    async def create_job(self, parameters: JobParameters) -> Job:
        """Create a new job"""
        job = Job(parameters=parameters)
        
        async with self._lock:
            self.jobs[job.id] = job
        
        logger.info(f"Created job {job.id} with engine '{parameters.engine}'")
        
        # Start processing in background
        asyncio.create_task(self._process_job(job.id))
        
        return job
    
    async def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID"""
        return self.jobs.get(job_id)
    
    async def list_jobs(self, status: Optional[JobStatus] = None) -> List[Job]:
        """List all jobs, optionally filtered by status"""
        jobs = list(self.jobs.values())
        
        if status:
            jobs = [j for j in jobs if j.status == status]
        
        # Sort by creation time, newest first
        jobs.sort(key=lambda j: j.created_at, reverse=True)
        
        return jobs
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job"""
        job = self.jobs.get(job_id)
        
        if not job:
            return False
        
        if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
            return False
        
        async with self._lock:
            job.status = JobStatus.CANCELLED
            job.message = "Cancelled by user"
            if job_id in self.running_jobs:
                self.running_jobs.remove(job_id)
        
        logger.info(f"Cancelled job {job_id}")
        return True
    
    async def delete_job(self, job_id: str) -> bool:
        """Delete a job"""
        if job_id not in self.jobs:
            return False
        
        await self.cancel_job(job_id)
        
        async with self._lock:
            del self.jobs[job_id]
        
        logger.info(f"Deleted job {job_id}")
        return True
    
    async def _process_job(self, job_id: str):
        """Process a job in the background with stage tracking"""
        job = self.jobs.get(job_id)
        if not job:
            return
        
        # Wait for slot if queue is full
        while len(self.running_jobs) >= self.max_concurrent:
            await asyncio.sleep(0.5)
            
            # Check if job was cancelled while waiting
            if job.status == JobStatus.CANCELLED:
                return
        
        # Start processing
        async with self._lock:
            self.running_jobs.add(job_id)
            job.status = JobStatus.PREPROCESSING
            job.started_at = datetime.utcnow()
            job.current_stage = "preprocessing"
            job.message = "Preparing for generation..."
        
        await self._trigger_status_hooks(job)
        logger.info(f"Started processing job {job_id}")
        
        try:
            # Get the appropriate engine
            engine = get_engine(job.parameters.engine)
            
            if not engine:
                raise ValueError(f"Unknown engine: {job.parameters.engine}")
            
            # Stage-aware progress callback
            def on_progress(progress: float, message: str = "", stage: Optional[str] = None):
                job.progress = progress
                if message:
                    job.message = message
                if stage:
                    # Update status based on stage
                    old_status = job.status
                    new_status = self._map_stage_to_status(stage)
                    
                    if new_status != old_status:
                        job.status = new_status
                        job.current_stage = stage
                        logger.info(f"Job {job_id} stage: {old_status.value} -> {new_status.value}")
                        
                        # Cleanup memory between stages
                        memory_manager.cleanup_stage(stage)
            
            # Generate the 3D model
            result = await engine.generate(job.parameters, on_progress)
            
            # Mark as completed
            async with self._lock:
                job.status = JobStatus.COMPLETED
                job.result = result
                job.completed_at = datetime.utcnow()
                job.progress = 1.0
                job.current_stage = "completed"
                job.message = "Completed successfully"
                self.running_jobs.remove(job_id)
            
            await self._trigger_status_hooks(job)
            logger.info(f"Completed job {job_id} in {result.generation_time:.2f}s")
            
            # Final cleanup
            memory_manager.cleanup_stage("job_completed")
            
        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            
            async with self._lock:
                job.status = JobStatus.FAILED
                job.error = str(e)
                job.completed_at = datetime.utcnow()
                job.current_stage = "failed"
                if job_id in self.running_jobs:
                    self.running_jobs.remove(job_id)
            
            await self._trigger_status_hooks(job)
            
            # Cleanup after failure
            memory_manager.aggressive_cleanup()
    
    def _map_stage_to_status(self, stage: str) -> JobStatus:
        """Map a processing stage name to JobStatus"""
        stage_lower = stage.lower()
        
        if "preprocess" in stage_lower or "prepare" in stage_lower:
            return JobStatus.PREPROCESSING
        elif "mesh" in stage_lower or "geometry" in stage_lower or "generate" in stage_lower:
            return JobStatus.GENERATING_MESH
        elif "texture" in stage_lower or "material" in stage_lower:
            return JobStatus.TEXTURING
        elif "export" in stage_lower or "save" in stage_lower or "write" in stage_lower:
            return JobStatus.EXPORTING
        else:
            return JobStatus.PREPROCESSING  # Default fallback


# Global job queue instance
job_queue = JobQueue()
