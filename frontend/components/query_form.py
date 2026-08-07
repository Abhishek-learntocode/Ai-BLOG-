import streamlit as st
from frontend.services.workspace_service import FrontendWorkspaceService
from frontend.services.blog_service import FrontendBlogService
from frontend.components.execution_timeline import render_execution_timeline
from frontend.utils.session import reset_blog_state


def render_query_form():
    """Renders the blog query input form with V9 Workspace support and seamless, jitter-free real-time SSE progress streaming."""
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
        st.session_state.active_milestone = "Starting LangGraph pipeline..."
        reset_blog_state()

        # Single persistent status block for seamless, jitter-free UI updates
        with st.status("⏱️ Processing LangGraph Workflow...", expanded=True) as status_box:
            # 1. Dedicated inline milestone text placeholder (updates smoothly in-place without layout tearing)
            milestone_placeholder = st.empty()
            milestone_placeholder.markdown("💡 **Progress Milestone:** `Starting LangGraph pipeline...`", help="Live business progress")

            # 2. Dedicated timeline expanders container (only re-renders when a node completes)
            timeline_placeholder = st.empty()
            with timeline_placeholder.container():
                render_execution_timeline(
                    timeline=st.session_state.execution_timeline,
                    is_running=True,
                    active_milestone=st.session_state.active_milestone
                )

            # Trigger real-time SSE streaming generation
            try:
                if active_ws_id:
                    ws_service = FrontendWorkspaceService()
                    stream_generator = ws_service.generate_blog_stream(active_ws_id, st.session_state.query, config=config)
                else:
                    service = FrontendBlogService()
                    stream_generator = service.generate_blog_stream(st.session_state.query, config=config)

                for chunk in stream_generator:
                    if chunk.get("event") == "error":
                        raise RuntimeError(chunk.get("detail", "Streaming error"))
                    elif chunk.get("event") == "progress_update":
                        milestone = chunk.get("milestone", "")
                        st.session_state.active_milestone = milestone
                        # Update ONLY the inline milestone text in-place (silky smooth, zero shaking!)
                        milestone_placeholder.markdown(f"💡 **Progress Milestone:** `{milestone}`")
                        status_box.update(label=f"⚡ {milestone}", state="running")
                    elif chunk.get("event") == "node_complete":
                        if chunk.get("execution_timeline"):
                            st.session_state.execution_timeline = chunk.get("execution_timeline")
                        if chunk.get("markdown"):
                            st.session_state.blog_markdown = chunk.get("markdown")
                        if chunk.get("title"):
                            st.session_state.blog_title = chunk.get("title")

                        # Re-render node expander timeline container ONCE per completed node
                        with timeline_placeholder.container():
                            render_execution_timeline(
                                timeline=st.session_state.execution_timeline,
                                is_running=True,
                                active_milestone=st.session_state.active_milestone
                            )

                status_box.update(label="✅ LangGraph Workflow Complete!", state="complete")

                # Finalize workspace state if running in active workspace mode
                if active_ws_id:
                    ws_service = FrontendWorkspaceService()
                    st.session_state.active_workspace = ws_service.get_workspace(active_ws_id)

            except Exception as exc:
                st.session_state.error = f"Failed to generate blog post: {str(exc)}"
            finally:
                st.session_state.is_loading = False
                st.rerun()
