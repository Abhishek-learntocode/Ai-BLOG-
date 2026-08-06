import sys
from pathlib import Path

# Ensure project root is in sys.path so 'frontend' package resolves cleanly when executed by Streamlit
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import streamlit as st
from frontend.pages.home import render_home_page

# Configure Streamlit Page
st.set_page_config(
    page_title="AI Blog Agent - Streamlit Application",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

if __name__ == "__main__":
    render_home_page()
