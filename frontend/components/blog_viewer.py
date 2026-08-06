import streamlit as st
from src.observability.dashboard import render_trace_dashboard


def render_blog_viewer():
    """Renders the generated blog post in Markdown format along with Version 9 Trace Analytics Dashboard."""
    if st.session_state.error:
        st.error(f"❌ Error: {st.session_state.error}")
        return

    if not st.session_state.blog_markdown:
        return

    st.markdown("---")

    # Version 9 Observability Execution Trace Dashboard (if report present)
    report = st.session_state.get("execution_report")
    if report:
        with st.expander("📊 Version 9 Hierarchical Execution Trace & Metrics", expanded=False):
            render_trace_dashboard(report)

    st.subheader(f"Generated Blog: {st.session_state.blog_title or 'Untitled'}")

    # Download Button
    file_slug = "".join([c if c.isalnum() else "_" for c in (st.session_state.query or "blog").lower()]).strip("_")[:30]
    filename = f"{file_slug}.md"

    st.download_button(
        label="📥 Download Blog Markdown (.md)",
        data=st.session_state.blog_markdown,
        file_name=filename,
        mime="text/markdown",
        use_container_width=True
    )

    # Render Markdown inside container
    with st.container():
        st.markdown(st.session_state.blog_markdown)
