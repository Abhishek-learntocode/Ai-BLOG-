import streamlit as st


def render_blog_viewer():
    """Renders the generated blog post in Markdown format with download option."""
    if st.session_state.error:
        st.error(f"❌ Error: {st.session_state.error}")
        return

    if not st.session_state.blog_markdown:
        return

    st.markdown("---")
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
