from fastapi import APIRouter, Depends, HTTPException, status
from src.api.schemas import GenerateBlogRequest, GenerateBlogResponse, HealthResponse
from src.api.dependencies import get_blog_service
from src.orchestration.blog_service import BlogService

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
@router.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Returns the API health status."""
    return HealthResponse(status="healthy")


@router.post("/blogs", response_model=GenerateBlogResponse, status_code=status.HTTP_201_CREATED, tags=["Blogs"])
@router.post("/api/v1/blogs", response_model=GenerateBlogResponse, status_code=status.HTTP_201_CREATED, tags=["Blogs"])
def create_blog(
    request: GenerateBlogRequest,
    service: BlogService = Depends(get_blog_service)
) -> GenerateBlogResponse:
    """Triggers the full blog generation pipeline for the requested query topic."""
    try:
        return service.generate_blog(request)
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(val_err))
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Pipeline error: {str(err)}")
