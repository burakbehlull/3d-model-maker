"""FastAPI application entry point"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from loguru import logger
import sys

from app.config import settings
from app.api.v1 import router as api_v1_router

# Configure logging with UTF-8 support
import locale
import io

# Set UTF-8 for Windows console without detaching stdout buffer
if sys.platform == 'win32':
    try:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.log_level,
)
logger.add(
    settings.log_file,
    rotation="10 MB",
    retention="1 week",
    level=settings.log_level,
)

# Create FastAPI app
app = FastAPI(
    title="Universal 3D Studio API",
    description="Backend API for Universal 3D Studio with hardware profiling and job management",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting Universal 3D Studio Backend")
    logger.info(f"Storage paths: uploads={settings.storage_uploads}, outputs={settings.storage_outputs}")
    logger.info(f"Hardware profile: {settings.hardware_profile}")
    settings.ensure_directories()
    

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Universal 3D Studio Backend")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "version": "0.1.0",
            "service": "universal-3d-studio-backend"
        }
    )


@app.get("/")
async def root():
    """Root endpoint - redirect to docs"""
    return {
        "message": "Universal 3D Studio API",
        "version": "0.1.0",
        "docs": "/docs",
        "api": "/api/v1"
    }


# Include API v1 routes
app.include_router(api_v1_router, prefix="/api/v1")

# Serve storage directory for model downloads
try:
    app.mount("/storage", StaticFiles(directory="storage"), name="storage")
    logger.info("Serving storage files from /storage")
except Exception as e:
    logger.warning(f"Storage not mounted: {e}")

# Serve static files (frontend build) if available
# This allows the backend to serve the web dashboard
try:
    app.mount("/app", StaticFiles(directory="../frontend/dist", html=True), name="frontend")
    logger.info("Serving frontend from /app")
except Exception as e:
    logger.warning(f"Frontend not mounted (build may not exist): {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.hot_reload,
        log_level=settings.log_level.lower(),
    )
