from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class EditingState(BaseModel):
    """LangGraph state schema for isolated section editing workflow."""

    workspace_id: str = Field(default="", description="Target workspace ID.")
    section_id: str = Field(default="", description="ID of section being edited.")
    operation: str = Field(default="IMPROVE", description="Editing operation type (IMPROVE, EXPAND, SHORTEN, REWRITE, CUSTOM).")
    instruction: Optional[str] = Field(default="", description="User custom instruction.")
    
    # Surrounding Context
    prev_section_content: Optional[str] = Field(default=None, description="Content of previous section for context flow.")
    current_section_title: str = Field(default="", description="Title/heading of section being edited.")
    current_section_content: str = Field(default="", description="Original content of section being edited.")
    next_section_content: Optional[str] = Field(default=None, description="Content of next section for context flow.")
    
    # Document Context
    document_title: str = Field(default="Untitled Blog", description="Parent blog document title.")
    target_audience: str = Field(default="Software Engineers", description="Target audience.")
    tone: str = Field(default="Professional", description="Writing tone.")
    
    # Execution Output
    candidate_title: Optional[str] = Field(default=None, description="Edited section title.")
    candidate_content: Optional[str] = Field(default=None, description="Generated candidate section text content.")
    validation_passed: bool = Field(default=True, description="Whether candidate edit passed quality validation.")
    validation_reason: Optional[str] = Field(default=None, description="Validation failure explanation.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Execution timeline and metrics.")
