from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class EditOperation(str, Enum):
    """Supported editing operations for document sections."""
    IMPROVE = "IMPROVE"
    EXPAND = "EXPAND"
    SHORTEN = "SHORTEN"
    REWRITE = "REWRITE"
    CUSTOM = "CUSTOM"


class EditRequest(BaseModel):
    """Request model for modifying a single document section."""
    workspace_id: Optional[str] = Field(default=None, description="ID of owning workspace.")
    document_id: Optional[str] = Field(default=None, description="ID of target document.")
    section_id: str = Field(description="ID of section to edit.")
    operation: EditOperation = Field(default=EditOperation.IMPROVE, description="Editing operation type.")
    instruction: Optional[str] = Field(default=None, description="Custom instruction or refinement request.")
