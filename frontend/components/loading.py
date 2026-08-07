"""
Loading & Execution Timeline display component for Streamlit.
Replaces legacy loading spinner with interactive LangGraph execution timeline preserving existing work.
"""

import streamlit as st
from frontend.components.execution_timeline import render_execution_timeline


def render_loading():
    """Displays interactive execution timeline while active or after completion, preserving work done so far."""
    existing_timeline = getattr(st.session_state, "execution_timeline", None)
    active_milestone = getattr(st.session_state, "active_milestone", None)
    if getattr(st.session_state, "is_loading", False):
        with st.status("⏱️ Processing LangGraph Workflow...", expanded=True) as status:
            render_execution_timeline(
                timeline=existing_timeline,
                is_running=True,
                active_milestone=active_milestone
            )
            status.update(label="⚡ Pipeline processing with live business progress updates. Please wait...", state="running")
    elif existing_timeline:
        render_execution_timeline(timeline=existing_timeline, is_running=False)
