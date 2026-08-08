import streamlit as st
from frontend.api import APIClient

api = APIClient()


def render_blog_view():
    """Renders active blog viewer with section display and single-section editing."""
    active_blog = st.session_state.get("active_blog")
    if not active_blog:
        return

    st.markdown("---")
    title = active_blog.get("title", "Untitled Blog")
    st.header(f"📖 {title}")

    content = active_blog.get("content", "")
    actual_word_count = len(content.split()) if content else 0
    min_word_count = active_blog.get("min_word_count", 0)
    max_word_count = active_blog.get("max_word_count", 500)
    blog_status = active_blog.get("status", "completed")
    run_id = active_blog.get("run_id")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Status", blog_status)
    with col2:
        st.metric("Minimum Words", min_word_count)
    with col3:
        st.metric("Maximum Words", max_word_count)
    with col4:
        st.metric("Actual Words", actual_word_count)

    if run_id:
        short_id = run_id[:8] if len(run_id) > 8 else run_id
        st.caption(f"Run ID: {short_id}...")

    st.markdown("---")

    file_slug = "".join([c if c.isalnum() else "_" for c in title.lower()]).strip("_")[:30] or "blog"
    st.download_button(
        label="📥 Download Blog Markdown (.md)",
        data=content,
        file_name=f"{file_slug}.md",
        mime="text/markdown",
        use_container_width=True
    )

    st.markdown("---")

    sections = active_blog.get("sections", [])
    if sections:
        st.subheader("Sections & Editing")
        sorted_sections = sorted(sections, key=lambda s: s.get("order", 1))

        for sec in sorted_sections:
            sec_id = sec.get("section_id")
            heading = sec.get("heading") or f"Section {sec.get('order', 1)}"
            sec_content = sec.get("content", "")

            with st.expander(f"📌 {heading}", expanded=False):
                st.markdown(sec_content)
                st.markdown("---")

                with st.form(key=f"edit_section_form_{sec_id}"):
                    st.caption("Edit Section")
                    col_op, col_prompt = st.columns([1, 2])
                    with col_op:
                        operation = st.selectbox(
                            "Operation",
                            ["improve", "shorten", "expand", "rewrite", "change_tone"],
                            key=f"op_{sec_id}"
                        )
                    with col_prompt:
                        custom_prompt = st.text_input(
                            "Custom Instruction (Optional)",
                            placeholder="e.g. Make this more concise and technical",
                            key=f"prompt_{sec_id}"
                        )
                    update_btn = st.form_submit_button("Update Section", use_container_width=True)

                if update_btn:
                    ws_id = active_blog["workspace_id"]
                    b_id = active_blog["blog_id"]
                    try:
                        with st.spinner("Updating section..."):
                            updated_blog = api.edit_section(
                                workspace_id=ws_id,
                                blog_id=b_id,
                                section_id=sec_id,
                                operation=operation,
                                custom_prompt=custom_prompt
                            )
                        st.session_state.active_blog = updated_blog
                        st.success("Section updated successfully!")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Section edit failed: {exc}")

    st.markdown("---")
    st.subheader("Full Blog Markdown")
    st.markdown(content)
