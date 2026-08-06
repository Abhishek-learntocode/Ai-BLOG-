import streamlit as st


def init_session_state() -> None:
    """Initializes Streamlit session state variables."""
    if "workspaces" not in st.session_state:
        st.session_state.workspaces = []
    if "active_workspace_id" not in st.session_state:
        st.session_state.active_workspace_id = None
    if "active_workspace" not in st.session_state:
        st.session_state.active_workspace = None
    if "query" not in st.session_state:
        st.session_state.query = ""
    if "tone" not in st.session_state:
        st.session_state.tone = "Professional"
    if "word_count" not in st.session_state:
        st.session_state.word_count = 2000
    if "target_audience" not in st.session_state:
        st.session_state.target_audience = "Software Engineers"
    if "language" not in st.session_state:
        st.session_state.language = "English"
    if "format" not in st.session_state:
        st.session_state.format = "Markdown"
    if "is_loading" not in st.session_state:
        st.session_state.is_loading = False
    if "blog_markdown" not in st.session_state:
        st.session_state.blog_markdown = None
    if "blog_title" not in st.session_state:
        st.session_state.blog_title = None
    if "error" not in st.session_state:
        st.session_state.error = None


def reset_blog_state() -> None:
    """Resets blog generation state."""
    st.session_state.blog_markdown = None
    st.session_state.blog_title = None
    st.session_state.error = None
