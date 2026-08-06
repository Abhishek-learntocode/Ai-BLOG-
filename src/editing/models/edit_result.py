from datetime import datetime, timezone
from pydantic import BaseModel, Field
from src.workspace.models import Section


class EditResult(BaseModel):
    """Result model containing the updated section and newly rendered document Markdown."""
    updated_section: Section = Field(description="Target section with updated content.")
    rendered_markdown: str = Field(description="Full rendered Markdown document.")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Timestamp of edit completion.")
