"""
API v1 router configuration.
Combines all endpoint routers.
"""
from fastapi import APIRouter
from app.api.v1.endpoints import documents, faces, verification

router = APIRouter()

# Include endpoint routers
router.include_router(
    documents.router,
    prefix="/documents",
    tags=["Documents"]
)

router.include_router(
    faces.router,
    prefix="/faces",
    tags=["Faces & Liveness"]
)

router.include_router(
    verification.router,
    prefix="/verification",
    tags=["Verification"]
)
