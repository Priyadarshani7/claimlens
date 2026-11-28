from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ClaimLens",
        "message": "Backend is running successfully"
    }