import streamlit as st
from frontend.utils.session import init_session_state
from frontend.components.sidebar import render_sidebar
from frontend.components.query_form import render_query_form
from frontend.components.loading import render_loading
from frontend.components.blog_viewer import render_blog_viewer


def render_home_page():
    """Renders the main Home Page layout."""
    init_session_state()
    render_sidebar()

    st.title("📝 AI Blog Generator Agent")
    st.markdown(
        "Enter any topic query below to launch an autonomous AI research & section-by-section writing pipeline."
    )
    st.markdown("---")

    render_query_form()
    render_loading()
    render_blog_viewer()
