import streamlit as st
from frontend.services.workspace_service import FrontendWorkspaceService
from frontend.services.blog_service import FrontendBlogService
from frontend.utils.session import reset_blog_state


def render_query_form():
    """Renders the blog query input form with V9 Workspace support."""
    st.subheader("Generate a Configurable Blog Post")
    active_ws_id = st.session_state.get("active_workspace_id")
    
    with st.form("blog_query_form"):
        query_input = st.text_input(
            "Enter Blog Topic or Query",
            placeholder="e.g. Explain LangGraph and Multi-Agent AI Architecture",
            help="Provide a topic or question to research and generate a comprehensive blog post."
        )

        st.markdown("#### Generation Preferences")
        col1, col2 = st.columns(2)
        with col1:
            tone = st.selectbox(
                "Tone",
                ["Professional", "Conversational", "Technical", "Academic", "Engaging", "Informative"],
                index=0
            )
            target_audience = st.selectbox(
                "Target Audience",
                ["Software Engineers", "Tech Executives", "General Tech Audience", "Data Scientists", "Beginners"],
                index=0
            )
            language = st.selectbox(
                "Language",
                ["English", "Spanish", "French", "German", "Mandarin", "Japanese"],
                index=0
            )
        with col2:
            word_count = st.number_input(
                "Target Word Count",
                min_value=500,
                max_value=10000,
                value=2000,
                step=250
            )
            fmt = st.selectbox(
                "Output Format",
                ["Markdown", "HTML", "Plain Text"],
                index=0
            )

        submit_button = st.form_submit_button("🚀 Generate Blog", use_container_width=True)

    if submit_button:
        if not query_input or not query_input.strip():
            st.error("⚠️ Query topic cannot be empty. Please enter a valid topic.")
            return

        config = {
            "tone": tone,
            "word_count": int(word_count),
            "target_audience": target_audience,
            "language": language,
            "format": fmt
        }

        st.session_state.query = query_input.strip()
        st.session_state.tone = tone
        st.session_state.word_count = int(word_count)
        st.session_state.target_audience = target_audience
        st.session_state.language = language
        st.session_state.format = fmt
        st.session_state.is_loading = True
        reset_blog_state()

        # Trigger generation
        try:
            if active_ws_id:
                ws_service = FrontendWorkspaceService()
                updated_ws = ws_service.generate_blog(active_ws_id, st.session_state.query, config=config)
                st.session_state.active_workspace = updated_ws
                doc = updated_ws.get("document", {})
                st.session_state.blog_title = updated_ws.get("title", st.session_state.query)
                st.session_state.blog_markdown = doc.get("rendered_content", "") if doc else ""
            else:
                service = FrontendBlogService()
                response_data = service.generate_blog(st.session_state.query, config=config)
                st.session_state.blog_title = response_data.get("title", st.session_state.query)
                st.session_state.blog_markdown = response_data.get("markdown", "")
        except Exception as exc:
            st.session_state.error = f"Failed to generate blog post: {str(exc)}"
        finally:
            st.session_state.is_loading = False
            st.rerun()
