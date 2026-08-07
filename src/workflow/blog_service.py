from typing import Tuple
from src.state.blog_state import BlogState
from src.api.schemas import GenerateBlogRequest, GenerateBlogResponse
from src.workflow.blog_workflow import BlogWorkflow


class BlogService:
    """Application facade for blog generation services, delegating pipeline execution to BlogWorkflow."""

    def __init__(self, workflow: BlogWorkflow):
        self.workflow = workflow

    def generate_blog_state(self, request: GenerateBlogRequest) -> Tuple[BlogState, str]:
        """Executes full blog generation pipeline via BlogWorkflow."""
        return self.workflow.run(request)

    def generate_blog(self, request: GenerateBlogRequest) -> GenerateBlogResponse:
        """Executes full blog generation pipeline and returns GenerateBlogResponse."""
        state, markdown_content = self.generate_blog_state(request)
        clean_query = request.query.strip()
        title = state.blueprint.title if (state.blueprint and state.blueprint.title) else clean_query

        return GenerateBlogResponse(
            title=title,
            markdown=markdown_content
        )
