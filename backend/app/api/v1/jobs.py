"""Job management endpoints"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from typing import List, Optional
from loguru import logger
import json
import shutil
from pathlib import Path

from app.models.job import Job, JobParameters, JobStatus
from app.core.job_queue import job_queue
from app.config import settings
from app.postprocessing.mesh_exporter import mesh_exporter

router = APIRouter()


@router.post("/image-to-3d", response_model=Job, status_code=201)
async def create_image_to_3d_job(
    images: List[UploadFile] = File(..., description="One or more input images"),
    engine: str = Form("mock", description="3D generation engine to use"),
    quality: str = Form("medium", description="Generation quality: low, medium, high, ultra"),
    texture_resolution: int = Form(1024, description="Texture resolution in pixels"),
    mesh_detail: str = Form("medium", description="Mesh detail level: low, medium, high"),
    output_format: str = Form("glb", description="Output format: glb, stl, obj, ply"),
    with_texture: bool = Form(True, description="Include textures in output"),
    hardware_profile: Optional[str] = Form(None, description="Override hardware profile: low_vram, balanced, high_detail"),
    ai_analysis: Optional[str] = Form(None, description="Optional JSON from AI image analysis"),
):
    """
    Create a new image-to-3D generation job
    
    Upload one or more images and configure generation parameters.
    Returns immediately with job ID for tracking progress.
    """
    # Validate images
    if not images:
        raise HTTPException(status_code=400, detail="At least one image is required")
    
    # Validate formats
    supported_image_formats = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    image_paths = []
    
    try:
        # Save uploaded images
        for idx, image in enumerate(images):
            # Validate file extension
            file_ext = Path(image.filename).suffix.lower()
            if file_ext not in supported_image_formats:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported image format: {file_ext}. Supported: {', '.join(supported_image_formats)}"
                )
            
            # Save to uploads directory
            upload_path = settings.storage_uploads / f"{engine}_{idx}_{image.filename}"
            with upload_path.open("wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
            
            image_paths.append(str(upload_path))
            logger.info(f"Uploaded image: {upload_path}")
        
        extra_params = {}
        enriched_prompt = None
        if ai_analysis:
            try:
                parsed_ai = json.loads(ai_analysis)
                extra_params["ai_analysis"] = parsed_ai
                # Build an enriched prompt from AI analysis for engines that support text/PBR hints
                parts = []
                if parsed_ai.get("object_category"):
                    parts.append(str(parsed_ai["object_category"]))
                if parsed_ai.get("summary"):
                    parts.append(str(parsed_ai["summary"]))
                if parsed_ai.get("surface_patterns"):
                    parts.append("Patterns: " + ", ".join(map(str, parsed_ai["surface_patterns"])))
                if parsed_ai.get("materials"):
                    mats = [m.get("name", "") for m in parsed_ai["materials"] if isinstance(m, dict)]
                    if mats:
                        parts.append("Materials: " + ", ".join(mats))
                enriched_prompt = " | ".join(parts) if parts else None
                logger.info(f"Attached AI analysis to job: {enriched_prompt}")
            except Exception as parse_err:
                logger.warning(f"Failed to parse ai_analysis JSON: {parse_err}")

        # Create job parameters
        params = JobParameters(
            engine=engine,
            output_format=output_format,
            input_images=image_paths,
            prompt=enriched_prompt,
            quality=quality,
            texture_resolution=texture_resolution,
            mesh_detail=mesh_detail,
            with_texture=with_texture,
            hardware_profile=hardware_profile,
            extra_params=extra_params,
        )
        
        # Validate output format
        if output_format not in settings.supported_formats_list:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported output format: {output_format}. Supported: {', '.join(settings.supported_formats_list)}"
            )
        
        # Create and queue job
        job = await job_queue.create_job(params)
        
        logger.info(f"Created image-to-3D job {job.id} with {len(images)} image(s)")
        
        return job
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating image-to-3D job: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create job: {str(e)}")


@router.post("", response_model=Job, status_code=201)
async def create_job(parameters: JobParameters):
    """
    Create a new 3D generation job (generic endpoint)
    
    Use this for future prompt-to-3D or other job types.
    For image-to-3D, prefer POST /jobs/image-to-3d endpoint.
    """
    try:
        job = await job_queue.create_job(parameters)
        return job
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{job_id}", response_model=Job)
async def get_job(job_id: str):
    """
    Get job status and details by ID
    
    Use this endpoint to poll for job progress and results.
    """
    job = await job_queue.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    return job


@router.get("", response_model=List[Job])
async def list_jobs(
    status: Optional[JobStatus] = Query(None, description="Filter by status"),
    limit: int = Query(50, description="Maximum number of jobs to return"),
):
    """
    List all jobs, optionally filtered by status
    
    Returns jobs sorted by creation time (newest first).
    """
    jobs = await job_queue.list_jobs(status=status)
    
    # Apply limit
    jobs = jobs[:limit]
    
    return jobs


@router.delete("/{job_id}")
async def delete_job(job_id: str):
    """
    Delete a job and its associated files
    
    Cancels the job if it's still running.
    """
    success = await job_queue.delete_job(job_id)
    
    if not success:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    return {"status": "deleted", "job_id": job_id, "message": "Job deleted successfully"}


@router.post("/{job_id}/cancel")
async def cancel_job(job_id: str):
    """
    Cancel a running or queued job
    """
    success = await job_queue.cancel_job(job_id)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail=f"Job {job_id} cannot be cancelled (not found or already completed)"
        )
    
    return {"status": "cancelled", "job_id": job_id, "message": "Job cancelled successfully"}


@router.get("/{job_id}/export")
async def export_job_result(
    job_id: str,
    format: str = Query("glb", description="Export format: glb, stl, obj, ply, 3mf")
):
    """
    Export job result in specified format
    
    Converts the original GLB output to the requested format and returns it as a downloadable file.
    
    Supported formats:
    - glb: Original GLB file (default)
    - stl: STL for 3D printing (binary)
    - obj: Wavefront OBJ (universal)
    - ply: PLY format (binary)
    - 3mf: 3D Manufacturing Format (3D printing)
    """
    # Get job
    job = await job_queue.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    # Check if job is completed
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Job is not completed yet. Current status: {job.status.value}"
        )
    
    # Check if result exists
    if not job.result or not job.result.output_file:
        raise HTTPException(
            status_code=404,
            detail="Job result file not found"
        )
    
    original_file = Path(job.result.output_file)
    
    if not original_file.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Output file not found: {original_file}"
        )
    
    # Validate format
    format = format.lower()
    if format not in mesh_exporter.SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format: {format}. Supported: {', '.join(mesh_exporter.SUPPORTED_FORMATS)}"
        )
    
    # If requesting original format, return directly
    original_format = original_file.suffix[1:].lower()  # Remove leading dot
    if format == original_format or (format == 'gltf' and original_format == 'glb'):
        logger.info(f"Serving original file: {original_file}")
        return FileResponse(
            path=str(original_file),
            media_type=_get_media_type(format),
            filename=f"{job_id}.{format}"
        )
    
    # Convert to requested format
    try:
        logger.info(f"Converting {original_file} to {format}")
        
        # Create export filename
        export_dir = settings.storage_outputs / "exports"
        export_dir.mkdir(exist_ok=True)
        
        export_file = export_dir / f"{job_id}_export.{format}"
        
        # Convert
        converted_path = mesh_exporter.convert_format(
            input_path=str(original_file),
            output_path=str(export_file),
            output_format=format,
            process=False  # Don't reprocess, already processed
        )
        
        logger.info(f"Conversion complete: {converted_path}")
        
        # Return converted file
        return FileResponse(
            path=str(converted_path),
            media_type=_get_media_type(format),
            filename=f"{job_id}.{format}"
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Export conversion failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to convert to {format}: {str(e)}"
        )


def _get_media_type(format: str) -> str:
    """Get media type for format"""
    media_types = {
        "glb": "model/gltf-binary",
        "gltf": "model/gltf+json",
        "stl": "model/stl",
        "obj": "model/obj",
        "ply": "model/ply",
        "3mf": "model/3mf",
    }
    return media_types.get(format.lower(), "application/octet-stream")
