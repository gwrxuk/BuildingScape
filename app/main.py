"""
BuildingScape AI - Main FastAPI Application
Urban Landscape Optimization Platform
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.routers import analysis, generation, optimization, data, integrations

# Initialize FastAPI app
app = FastAPI(
    title="BuildingScape AI",
    description="Urban Landscape Optimization Platform using Generative AI and Spatial Analysis",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(analysis.router, prefix="/api/analysis", tags=["Spatial Analysis"])
app.include_router(generation.router, prefix="/api/generation", tags=["Generative AI"])
app.include_router(optimization.router, prefix="/api/optimization", tags=["Optimization"])
app.include_router(data.router, prefix="/api/data", tags=["Data Management"])
app.include_router(integrations.router, prefix="/api/integrations", tags=["Design Tool Integrations"])

# Mount static files for frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Root endpoint - serve frontend
@app.get("/")
async def root():
    """Serve the main frontend application"""
    index_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "message": "BuildingScape AI - Urban Landscape Optimization Platform",
        "version": "0.1.0",
        "docs": "/api/docs"
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "BuildingScape AI",
        "version": "0.1.0"
    }

@app.get("/api/info")
async def api_info():
    """API information endpoint"""
    return {
        "name": "BuildingScape AI API",
        "version": "0.1.0",
        "description": "Urban Landscape Optimization Platform",
        "modules": {
            "spatial_analysis": "GIS-based spatial analysis and assessment",
            "generative_ai": "Neural network-based landscape generation",
            "optimization": "Multi-objective optimization engine",
            "data_management": "Dataset handling and preprocessing",
            "integrations": "External design tool connectivity"
        },
        "endpoints": {
            "analysis": "/api/analysis",
            "generation": "/api/generation",
            "optimization": "/api/optimization",
            "data": "/api/data",
            "integrations": "/api/integrations"
        }
    }

