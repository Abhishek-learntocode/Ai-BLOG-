import streamlit as st


def init_session_state() -> None:
    """Initializes Streamlit session state variables."""
    if "query" not in st.session_state:
        st.session_state.query = ""
    if "is_loading" not in st.session_state:
        st.session_state.is_loading = False
    if "blog_markdown" not in st.session_state:
        st.session_state.blog_markdown = None
    if "blog_title" not in st.session_state:
        st.session_state.blog_title = None
    if "execution_report" not in st.session_state:
        st.session_state.execution_report = None
    if "error" not in st.session_state:
        st.session_state.error = None


def reset_blog_state() -> None:
    """Resets blog generation state."""
    st.session_state.blog_markdown = None
    st.session_state.blog_title = None
    st.session_state.execution_report = None
    st.session_state.error = None
