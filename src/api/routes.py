import json
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from src.api.schemas import GenerateBlogRequest, GenerateBlogResponse, HealthResponse
from src.api.dependencies import get_blog_service
from src.workflow.blog_service import BlogService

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


@router.post("/blogs/stream", tags=["Blogs"])
@router.post("/api/v1/blogs/stream", tags=["Blogs"])
async def create_blog_stream(
    request: GenerateBlogRequest,
    service: BlogService = Depends(get_blog_service)
):
    """Streams real-time LangGraph execution node events via Server-Sent Events (SSE)."""
    async def sse_event_generator():
        try:
            async for update in service.generate_blog_stream(request):
                yield f"data: {json.dumps(update)}\n\n"
        except ValueError as val_err:
            err_payload = {"event": "error", "detail": str(val_err)}
            yield f"data: {json.dumps(err_payload)}\n\n"
        except Exception as err:
            err_payload = {"event": "error", "detail": f"Pipeline error: {str(err)}"}
            yield f"data: {json.dumps(err_payload)}\n\n"

    return StreamingResponse(sse_event_generator(), media_type="text/event-stream")
