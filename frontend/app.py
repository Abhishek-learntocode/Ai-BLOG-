import sys
from pathlib import Path

# Ensure project root is in sys.path so 'frontend' package resolves cleanly when executed by Streamlit
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import streamlit as st
from frontend.components.sidebar import render_sidebar
from frontend.components.generation import render_generation_form
from frontend.components.blog import render_blog_view

# Configure Streamlit Page
st.set_page_config(
    page_title="AI Blog Agent",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Minimal Session State
if "active_workspace_id" not in st.session_state:
    st.session_state.active_workspace_id = None
if "active_blog_id" not in st.session_state:
    st.session_state.active_blog_id = None
if "active_blog" not in st.session_state:
    st.session_state.active_blog = None


def main():
    render_sidebar()

    active_ws_id = st.session_state.get("active_workspace_id")
    if active_ws_id:
        render_generation_form()
        render_blog_view()
    else:
        st.title("📝 AI Blog Agent")
        st.info("Please create or select a workspace in the sidebar to get started.")


if __name__ == "__main__":
    main()
