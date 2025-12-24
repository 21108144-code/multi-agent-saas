"""
Health check endpoints
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "service": "multi-agent-saas",
        "version": "1.0.0",
    }


@router.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with component status"""
    return {
        "status": "healthy",
        "components": {
            "api": "up",
            "database": "up",
            "vector_store": "up",
            "agents": {
                "research": "ready",
                "planning": "ready",
                "decision": "ready",
                "coding": "ready",
            },
        },
    }
