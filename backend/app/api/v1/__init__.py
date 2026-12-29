"""API v1 router"""

from fastapi import APIRouter

from app.api.v1 import hardware, jobs, engines, ai

router = APIRouter()

router.include_router(hardware.router, prefix="/hardware", tags=["hardware"])
router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
router.include_router(engines.router, prefix="/engines", tags=["engines"])
router.include_router(ai.router, prefix="/ai", tags=["ai"])

__all__ = ["router"]
