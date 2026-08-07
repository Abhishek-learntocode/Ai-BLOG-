from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from src.editing.models.edit_request import EditRequest, EditOperation
from src.editing.models.edit_result import EditResult
from src.editing.services.editing_service import EditingService

from src.core.container import get_container

router = APIRouter(tags=["Editing"])


def get_editing_service() -> EditingService:
    """Dependency provider for EditingService from Composition Root."""
    return get_container().editing_service


class SectionEditApiPayload(BaseModel):
    """Payload schema for section editing API endpoint."""
    operation: EditOperation = Field(default=EditOperation.IMPROVE, description="Edit operation type.")
    instruction: Optional[str] = Field(default=None, description="Optional custom instruction.")


@router.post("/workspaces/{workspace_id}/sections/{section_id}/edit", response_model=EditResult, status_code=status.HTTP_200_OK)
@router.post("/api/v1/workspaces/{workspace_id}/sections/{section_id}/edit", response_model=EditResult, status_code=status.HTTP_200_OK)
def edit_section_endpoint(
    workspace_id: str,
    section_id: str,
    payload: SectionEditApiPayload = SectionEditApiPayload(),
    service: EditingService = Depends(get_editing_service)
) -> EditResult:
    """Edits a single document section in the specified workspace."""
    edit_req = EditRequest(
        workspace_id=workspace_id,
        section_id=section_id,
        operation=payload.operation,
        instruction=payload.instruction
    )
    try:
        return service.edit_section(edit_req)
    except KeyError as key_err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(key_err))
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(val_err))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Section editing error: {str(exc)}")
