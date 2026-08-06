import streamlit as st
from frontend.services.blog_service import FrontendBlogService
from frontend.utils.session import reset_blog_state


def render_query_form():
    """Renders the blog query input form."""
    st.subheader("Generate a Blog Post")
    
    with st.form("blog_query_form"):
        query_input = st.text_input(
            "Enter Blog Topic or Query",
            placeholder="e.g. Observability in Autonomous AI Agent Pipelines in 2026",
            help="Provide a topic or question to research and generate a comprehensive blog post."
        )
        submit_button = st.form_submit_button("🚀 Generate Blog", use_container_width=True)

    if submit_button:
        if not query_input or not query_input.strip():
            st.error("⚠️ Query topic cannot be empty. Please enter a valid topic.")
            return

        st.session_state.query = query_input.strip()
        st.session_state.is_loading = True
        reset_blog_state()

        # Trigger generation
        try:
            service = FrontendBlogService()
            response_data = service.generate_blog(st.session_state.query)
            st.session_state.blog_title = response_data.get("title", st.session_state.query)
            st.session_state.blog_markdown = response_data.get("markdown", "")
            st.session_state.execution_report = response_data.get("execution_report", None)
        except Exception as exc:
            st.session_state.error = f"Failed to generate blog post: {str(exc)}"
        finally:
            st.session_state.is_loading = False
            st.rerun()
