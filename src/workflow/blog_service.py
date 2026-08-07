import uuid
import asyncio
import contextvars
from typing import Tuple, Optional, AsyncGenerator, Dict, Any, Callable
from langgraph.graph.state import CompiledStateGraph
from src.state.blog_state import BlogState
from src.api.schemas import GenerateBlogRequest, GenerateBlogResponse

# ContextVar for safe, serializable progress callback propagation across async/sync execution context
_progress_callback_var: contextvars.ContextVar[Optional[Callable[[str, str], None]]] = contextvars.ContextVar("progress_callback", default=None)


def emit_progress(milestone: str, node: str = "Execution"):
    """Emits live business progress update if a progress callback is active in context."""
    cb = _progress_callback_var.get()
    if cb:
        cb(milestone, node)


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

    async def generate_blog_stream(
        self,
        request: GenerateBlogRequest,
        thread_id: Optional[str] = None,
        on_complete: Optional[Callable[[BlogState], None]] = None,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Asynchronously streams LangGraph node completion & live business milestone events using graph.astream()."""
        if not request or not request.query or not request.query.strip():
            raise ValueError("GenerateBlogRequest query cannot be empty.")

        progress_queue: asyncio.Queue = asyncio.Queue()

        def on_progress(milestone: str, node: str = "Execution"):
            progress_queue.put_nowait({
                "event": "progress_update",
                "node": node,
                "milestone": milestone
            })

        token = _progress_callback_var.set(on_progress)
        final_state: Optional[BlogState] = None
        try:
            initial_state = BlogState(request=request)
            active_thread_id = thread_id or str(uuid.uuid4())
            config = {"configurable": {"thread_id": active_thread_id}}

            # Stream node execution updates natively via LangGraph astream()
            async for event in self.graph.astream(initial_state, config=config):
                # Flush any pending live sub-node business progress updates first
                while not progress_queue.empty():
                    yield progress_queue.get_nowait()

                for node_name, state in event.items():
                    if isinstance(state, BlogState):
                        st_obj = state
                    elif isinstance(state, dict):
                        st_obj = BlogState.model_validate(state)
                    else:
                        st_obj = initial_state

                    final_state = st_obj
                    timeline = st_obj.metadata.get("execution_timeline", []) if st_obj.metadata else []
                    markdown = st_obj.rendered_markdown or ""
                    title = st_obj.blueprint.title if (st_obj.blueprint and st_obj.blueprint.title) else request.query.strip()

                    yield {
                        "event": "node_complete",
                        "node": node_name,
                        "title": title,
                        "markdown": markdown,
                        "execution_timeline": timeline
                    }

            # Final flush of any remaining milestone updates
            while not progress_queue.empty():
                yield progress_queue.get_nowait()

            if on_complete and final_state:
                on_complete(final_state)

        finally:
            _progress_callback_var.reset(token)

    def generate_blog(self, request: GenerateBlogRequest, thread_id: Optional[str] = None) -> GenerateBlogResponse:
        """Executes full blog generation pipeline and returns GenerateBlogResponse payload."""
        state, markdown_content = self.generate_blog_state(request, thread_id=thread_id)
        clean_query = request.query.strip()
        title = state.blueprint.title if (state.blueprint and state.blueprint.title) else clean_query

        timeline = state.metadata.get("execution_timeline", []) if (state and state.metadata) else None

        return GenerateBlogResponse(
            title=title,
            markdown=markdown_content,
            execution_timeline=timeline
        )
