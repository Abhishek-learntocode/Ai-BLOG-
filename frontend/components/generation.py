import streamlit as st
from typing import Optional, Dict, Any
from frontend.api import APIClient

api = APIClient()

AUDIENCE_OPTIONS = [
    "General",
    "Students",
    "Developers",
    "Researchers",
    "Business",
    "Beginners",
    "Advanced",
]

TONE_OPTIONS = [
    "Professional",
    "Technical",
    "Conversational",
    "Educational",
    "Formal",
    "Casual",
]


def render_generation_form():
    """Renders simple blog generation form for active workspace."""
    active_ws_id = st.session_state.get("active_workspace_id")
    if not active_ws_id:
        st.info("Select or create a workspace in the sidebar to start generating blogs.")
        return

    st.subheader("Generate Blog")
    with st.form("blog_generation_form"):
        user_query = st.text_input(
            "Blog Query",
            placeholder="e.g. Explain AI agents to software developers"
        )

        with st.expander("Optional Blog Details", expanded=False):
            min_word_count = st.number_input(
                "Minimum Words",
                min_value=0,
                max_value=5000,
                value=0,
                step=50,
                help="Minimum word count. Defaults to 0 if not specified."
            )
            max_word_count = st.number_input(
                "Maximum Words",
                min_value=0,
                max_value=5000,
                value=500,
                step=50,
                help="Maximum word limit. Defaults to 500."
            )
            target_audience = st.selectbox(
                "Target Audience",
                AUDIENCE_OPTIONS,
                index=2,
            )
            tone = st.selectbox(
                "Tone",
                TONE_OPTIONS,
                index=1,
            )

        submit_btn = st.form_submit_button("🚀 Generate Blog", use_container_width=True)

    if submit_btn:
        if not user_query or not user_query.strip():
            st.error("Please enter a blog query.")
            return

        min_val = int(min_word_count) if min_word_count is not None else 0
        max_val = int(max_word_count) if max_word_count is not None else 500

        if min_val > max_val:
            st.error(f"Minimum words ({min_val}) cannot exceed maximum words ({max_val}).")
            return

        blog_details: Dict[str, Any] = {
            "min_word_count": min_val,
            "word_limit": max_val,
            "target_audience": target_audience,
            "tone": tone,
        }

        try:
            with st.spinner("Generating blog..."):
                res = api.generate_blog(
                    workspace_id=active_ws_id,
                    user_query=user_query.strip(),
                    blog_details=blog_details
                )
            st.session_state.active_blog = res
            st.session_state.active_blog_id = res.get("blog_id")
            st.success("Blog generated successfully!")
            st.rerun()
        except Exception as exc:
            st.error(f"Blog generation failed: {exc}")
