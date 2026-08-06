import streamlit as st
from frontend.utils.session import init_session_state
from frontend.components.sidebar import render_sidebar
from frontend.components.query_form import render_query_form
from frontend.components.loading import render_loading
from frontend.components.blog_viewer import render_blog_viewer


def render_home_page():
    """Renders the main Home Page layout displaying the active workspace."""
    init_session_state()
    render_sidebar()

    active_ws = st.session_state.get("active_workspace")
    ws_title = active_ws.get("title", "AI Blog Generator Agent") if active_ws else "AI Blog Generator Agent"
    ws_status = active_ws.get("status", "CREATED") if active_ws else None

    st.title(f"📝 {ws_title}")
    if ws_status:
        st.caption(f"Active Workspace Status: `{ws_status}`")

    st.markdown("---")

    # If active workspace has a document, populate session state for viewer
    if active_ws and active_ws.get("document"):
        doc = active_ws["document"]
        st.session_state.blog_markdown = doc.get("rendered_content", "")
        state_data = doc.get("state")
        if state_data and isinstance(state_data, dict) and state_data.get("blueprint"):
            st.session_state.blog_title = state_data["blueprint"].get("title", ws_title)
        else:
            st.session_state.blog_title = ws_title

    render_query_form()
    render_loading()
    render_blog_viewer()
