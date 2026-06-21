from fastapi import APIRouter


def get_version_router(version: str) -> APIRouter:
    """Create a version-prefixed API router."""
    return APIRouter(prefix=f"/{version}")
