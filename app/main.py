"""Main FastAPI application"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    🍊 Citrus Smart Categorization Engine

    Auto-categorize receipts with ML, learn from corrections.

    ## Features
    - ML categorization (Logistic Regression/Random Forest)
    - Industry templates (Restaurant, Retail, etc.)
    - Tax mapping (IRS Schedule C, CRA, HMRC)
    - Learning from user corrections
    - Bulk recategorization
    - Category hierarchies
    - Smart tag suggestions
    - Duplicate detection
    - Vendor normalization
    """
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router, prefix=settings.api_prefix)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }


@app.on_event("startup")
async def startup_event():
    """Startup tasks"""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"ML Model Type: {settings.ml_model_type}")
    logger.info(f"API Prefix: {settings.api_prefix}")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown tasks"""
    logger.info(f"Shutting down {settings.app_name}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
