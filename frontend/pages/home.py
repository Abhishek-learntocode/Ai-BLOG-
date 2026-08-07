import streamlit as st
from frontend.utils.session import init_session_state, load_workspace_document, get_attr
from frontend.components.sidebar import render_sidebar
from frontend.components.query_form import render_query_form
from frontend.components.loading import render_loading
from frontend.components.blog_viewer import render_blog_viewer


def render_home_page():
    """Renders the main Home Page layout displaying the active workspace and document hierarchy."""
    init_session_state()
    render_sidebar()

    active_ws = st.session_state.get("active_workspace")
    ws_title = get_attr(active_ws, "title", "AI Blog Generator Agent")
    ws_status = get_attr(active_ws, "status", "CREATED")

    st.title(f"📁 {ws_title}")
    if ws_status:
        st.caption(f"Active Workspace Status: `{ws_status}`")

    st.markdown("---")

    # Load document details into session state if workspace is active
    if active_ws:
        load_workspace_document(active_ws)

    render_query_form()
    render_loading()
    render_blog_viewer()
