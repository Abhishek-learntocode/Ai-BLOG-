import streamlit as st


def render_loading():
    """Displays progress spinner while backend processing is active."""
    if st.session_state.is_loading:
        with st.status("🔍 Executing AI Research & Blog Generation Pipeline...", expanded=True) as status:
            st.write("1. Gathering knowledge from DuckDuckGo, Wikipedia, & Arxiv...")
            st.write("2. Constructing structured BlogBlueprint with LangChain...")
            st.write("3. Writing blog content section-by-section with Ollama...")
            st.write("4. Assembling final Markdown document...")
            status.update(label="⚡ Pipeline execution in progress. Please wait...", state="running")
