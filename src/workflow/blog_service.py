import uuid
from typing import Tuple, Optional
from langgraph.graph.state import CompiledStateGraph
from src.state.blog_state import BlogState
from src.api.schemas import GenerateBlogRequest, GenerateBlogResponse


class BlogService:
    """Application entry point for blog generation services, invoking compiled LangGraph DAG."""

    def __init__(self, graph: CompiledStateGraph):
        self.graph = graph

    def generate_blog_state(self, request: GenerateBlogRequest, thread_id: Optional[str] = None) -> Tuple[BlogState, str]:
        """Executes full blog generation pipeline via CompiledStateGraph."""
        if not request or not request.query or not request.query.strip():
            raise ValueError("GenerateBlogRequest query cannot be empty.")

        initial_state = BlogState(request=request)
        active_thread_id = thread_id or str(uuid.uuid4())
        config = {"configurable": {"thread_id": active_thread_id}}

        # Invoke LangGraph workflow execution directly on compiled graph
        result = self.graph.invoke(initial_state, config=config)

        if isinstance(result, BlogState):
            final_state = result
        elif isinstance(result, dict):
            final_state = BlogState.model_validate(result)
        else:
            final_state = initial_state

        markdown_content = final_state.rendered_markdown or ""
        return final_state, markdown_content

    def generate_blog(self, request: GenerateBlogRequest, thread_id: Optional[str] = None) -> GenerateBlogResponse:
        """Executes full blog generation pipeline and returns GenerateBlogResponse payload."""
        state, markdown_content = self.generate_blog_state(request, thread_id=thread_id)
        clean_query = request.query.strip()
        title = state.blueprint.title if (state.blueprint and state.blueprint.title) else clean_query

        return GenerateBlogResponse(
            title=title,
            markdown=markdown_content
        )
