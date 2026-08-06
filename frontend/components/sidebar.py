import streamlit as st
from frontend.services.blog_service import FrontendBlogService
from frontend.config import FrontendConfig


def render_sidebar():
    """Renders Streamlit sidebar with system info and backend status."""
    with st.sidebar:
        st.title("🤖 AI Blog Agent")
        st.caption("Version 7.0 - Streamlit & FastAPI")
        st.markdown("---")

        st.subheader("System Status")
        service = FrontendBlogService()
        is_healthy = service.check_backend_health()

        if is_healthy:
            st.success("🟢 Backend Connected (`healthy`)")
        else:
            st.error("🔴 Backend Disconnected")
            st.caption(f"Target URL: `{FrontendConfig.BACKEND_URL}`")

        st.markdown("---")
        st.subheader("Features")
        st.markdown(
            "- **Online Research**: DuckDuckGo, Wikipedia, Arxiv\n"
            "- **LLM Orchestration**: LangChain & Ollama (`qwen2.5:3b`)\n"
            "- **State-Driven Workflow**: Single `BlogState` enrichment\n"
            "- **REST Architecture**: FastAPI & Pydantic"
        )
