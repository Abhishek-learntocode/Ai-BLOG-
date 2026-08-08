import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, field_validator


class WorkspaceStatus(str, Enum):
    """Lifecycle status of a workspace."""
    CREATED = "CREATED"
    GENERATING = "GENERATING"
    READY = "READY"
    FAILED = "FAILED"
    ARCHIVED = "ARCHIVED"


class SectionStatus(str, Enum):
    """Execution status for a section during generation."""
    PENDING = "PENDING"
    WRITING = "WRITING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class BlogSection(BaseModel):
    """Represents a single section in a Blog."""
    section_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique section ID.")
    heading: str = Field(default="", description="Section heading/title.")
    order: int = Field(default=1, description="1-indexed sequence order of section.")
    content: str = Field(default="", description="Section text content.")
    objective: str = Field(default="", description="Objective explaining what section covers.")
    key_points: List[str] = Field(default_factory=list, description="Key points for section.")
    estimated_word_count: int = Field(default=150, description="Target estimated section word count.")
    generated_content: str = Field(default="", description="Generated section text content.")
    status: SectionStatus = Field(default=SectionStatus.PENDING, description="Status of section.")

    @property
    def id(self) -> str:
        return self.section_id

    @property
    def title(self) -> str:
        return self.heading


# Alias for backward compatibility
Section = BlogSection


class Blog(BaseModel):
    """Represents a Blog belonging to a Workspace."""
    blog_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique blog ID.")
    workspace_id: str = Field(default="", description="ID of owning workspace.")
    title: str = Field(default="Untitled Blog", description="Title of the blog.")
    content: str = Field(default="", description="Full markdown content.")
    sections: List[BlogSection] = Field(default_factory=list, description="List of blog sections.")
    min_word_count: int = Field(default=0, description="Minimum word count constraint.")
    max_word_count: int = Field(default=500, description="Strict maximum word count limit.")
    status: str = Field(default="generating", description="Status of the blog.")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation timestamp.")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update timestamp.")

    @property
    def id(self) -> str:
        return self.blog_id

    @property
    def rendered_content(self) -> str:
        return self.content


# Alias for backward compatibility
Document = Blog


class Workspace(BaseModel):
    """Represents a workspace session owning multiple blogs."""
    workspace_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique workspace ID.")
    workspace_name: str = Field(default="Untitled Workspace", description="Name of the workspace.")
    status: WorkspaceStatus = Field(default=WorkspaceStatus.CREATED, description="Workspace status.")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation timestamp.")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update timestamp.")
    blogs: List[Blog] = Field(default_factory=list, description="List of blogs in this workspace.")

    @property
    def id(self) -> str:
        return self.workspace_id

    @property
    def title(self) -> str:
        return self.workspace_name

    @property
    def documents(self) -> List[Blog]:
        return self.blogs

    @property
    def document(self) -> Optional[Blog]:
        return self.blogs[-1] if self.blogs else None


class CreateWorkspaceRequest(BaseModel):
    """Payload for workspace creation endpoint."""
    workspace_name: Optional[str] = Field(default="Untitled Workspace", description="User specified name for workspace.")
    title: Optional[str] = Field(default=None, description="Legacy name field.")

    def get_name(self) -> str:
        if self.workspace_name and self.workspace_name.strip():
            return self.workspace_name.strip()
        if self.title and self.title.strip():
            return self.title.strip()
        return "Untitled Workspace"



class ResearchResult(BaseModel):
    """Individual research source item."""
    title: str = Field(description="Title of research item.")
    url: str = Field(description="URL source link.")
    content: str = Field(description="Summary text or snippet.")
    provider: str = Field(description="Search provider name.")


class ResearchContext(BaseModel):
    """Aggregated research findings."""
    query: str = Field(description="Search topic query.")
    results: List[ResearchResult] = Field(default_factory=list, description="Collected research items.")
    warnings: List[str] = Field(default_factory=list, description="Warnings or execution notes.")

    @property
    def has_results(self) -> bool:
        return len(self.results) > 0

    def format_summary(self) -> str:
        if not self.results:
            return "No research context collected."
        summary_lines = []
        for idx, res in enumerate(self.results, 1):
            summary_lines.append(f"[{idx}] {res.title} ({res.provider}): {res.content[:250]}")
        return "\n".join(summary_lines)


class BlogPlan(BaseModel):
    """Represents the BlogPlan generated by Planner."""
    title: str = Field(description="Catchy title for the blog post.")
    audience: str = Field(default="Software Engineers", description="Target audience for the blog post.")
    tone_style: str = Field(default="Professional", description="Tone or style of writing.")
    estimated_read_time: str = Field(default="3 min read", description="Estimated reading time.")
    max_word_count: int = Field(default=500, description="Strict maximum word count limit.")
    min_word_count: int = Field(default=0, description="Minimum word count constraint.")
    constraints: List[str] = Field(default_factory=list, description="Constraints and formatting rules.")
    outline: List[str] = Field(default_factory=list, description="Section outline titles.")
    key_points: List[str] = Field(default_factory=list, description="Key points to cover.")
    sections: List[BlogSection] = Field(default_factory=list, description="Dynamic list of section plans.")

    @field_validator("sections")
    @classmethod
    def sections_must_exist(cls, value: List[BlogSection]) -> List[BlogSection]:
        if not value or len(value) == 0:
            raise ValueError("BlogPlan must contain at least one section.")
        return value



# Alias for backward compatibility
BlogBlueprint = BlogPlan


class BlogState(BaseModel):
    """BlogState is the single shared state flowing through every stage of the generation graph."""
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique execution run ID.")
    workspace_id: str = Field(default="", description="Target workspace ID.")
    blog_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Generated blog ID.")
    user_query: str = Field(default="", description="User query / topic.")
    normalized_query: str = Field(default="", description="Normalized query topic.")
    blog_details: Optional[Any] = Field(default=None, description="Optional user blog details/constraints.")

    research_context: Optional[ResearchContext] = Field(default=None, description="Collected research context.")
    blog_plan: Optional[BlogBlueprint] = Field(default=None, description="Generated BlogPlan / blueprint.")
    generated_sections: List[BlogSection] = Field(default_factory=list, description="Generated sections list.")
    rendered_markdown: str = Field(default="", description="Final assembled blog markdown content.")
    validation_result: Optional[Dict[str, Any]] = Field(default=None, description="Validation result summary.")
    status: str = Field(default="generating", description="Pipeline status: generating, ready, failed.")

    request: Optional[Any] = Field(default=None, description="Original user request payload.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Pipeline execution metadata.")

    @property
    def query(self) -> str:
        if self.user_query:
            return self.user_query
        if self.request and hasattr(self.request, "get_query"):
            return self.request.get_query()
        return ""

    @property
    def blueprint(self) -> Optional[BlogBlueprint]:
        return self.blog_plan

    @blueprint.setter
    def blueprint(self, value: Optional[BlogBlueprint]) -> None:
        self.blog_plan = value


class EditingState(BaseModel):
    """LangGraph state schema for section editing graph workflow."""
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique execution run ID.")
    workspace_id: str = Field(default="", description="Target workspace ID.")
    blog_id: str = Field(default="", description="Target blog ID.")
    section_id: str = Field(default="", description="ID of section being edited.")
    edit_operation: str = Field(default="IMPROVE", description="Editing operation type (IMPROVE, EXPAND, SHORTEN, REWRITE, CUSTOM).")
    custom_prompt: Optional[str] = Field(default="", description="Optional custom prompt / user instruction.")

    current_section_title: str = Field(default="", description="Title/heading of section being edited.")
    current_section_content: str = Field(default="", description="Original content of section being edited.")
    prev_section_content: Optional[str] = Field(default=None, description="Content of previous section.")
    next_section_content: Optional[str] = Field(default=None, description="Content of next section.")

    document_title: str = Field(default="Untitled Blog", description="Parent blog title.")
    target_audience: str = Field(default="Software Engineers", description="Target audience.")
    tone: str = Field(default="Professional", description="Writing tone.")
    max_word_count: int = Field(default=500, description="Maximum word count limit for complete blog.")
    min_word_count: int = Field(default=0, description="Minimum word count constraint for complete blog.")

    original_blog: Optional[Any] = Field(default=None, description="Original blog model snapshot.")
    original_section: Optional[BlogSection] = Field(default=None, description="Target section being edited.")
    edited_section: Optional[BlogSection] = Field(default=None, description="Replacement edited section.")
    edited_sections: List[BlogSection] = Field(default_factory=list, description="In-memory list of updated sections.")
    assembled_content: str = Field(default="", description="Reassembled complete blog content.")
    ai_generated_section_content: Optional[str] = Field(default=None, description="AI generated edited section content.")
    validation_passed: bool = Field(default=True, description="Whether section edit passed validation.")
    validation_reason: Optional[str] = Field(default=None, description="Validation summary or error explanation.")
    validation_result: Optional[Dict[str, Any]] = Field(default=None, description="Validation result summary dict.")
    status: str = Field(default="pending", description="Status of section edit execution.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Execution timeline and metrics.")

    @property
    def operation(self) -> str:
        return self.edit_operation

    @operation.setter
    def operation(self, val: str) -> None:
        self.edit_operation = val

    @property
    def instruction(self) -> Optional[str]:
        return self.custom_prompt

    @instruction.setter
    def instruction(self, val: Optional[str]) -> None:
        self.custom_prompt = val

    @property
    def candidate_content(self) -> Optional[str]:
        return self.ai_generated_section_content

    @candidate_content.setter
    def candidate_content(self, val: Optional[str]) -> None:
        self.ai_generated_section_content = val
