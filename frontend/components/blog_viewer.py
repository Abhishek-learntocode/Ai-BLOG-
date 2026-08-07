import streamlit as st
from frontend.services.workspace_service import FrontendWorkspaceService


def render_blog_viewer():
    """Renders the generated blog post with section-level editing controls for V11."""
    if st.session_state.error:
        st.error(f"❌ Error: {st.session_state.error}")
        return

    active_ws = st.session_state.get("active_workspace")
    doc = active_ws.get("document") if active_ws else None

    markdown_content = (doc.get("rendered_content") if doc else None) or st.session_state.blog_markdown
    if not markdown_content:
        return

    st.markdown("---")
    st.subheader(f"Generated Blog: {st.session_state.blog_title or 'Untitled'}")

    # Download Button
    file_slug = "".join([c if c.isalnum() else "_" for c in (st.session_state.query or "blog").lower()]).strip("_")[:30]
    filename = f"{file_slug}.md"

    st.download_button(
        label="📥 Download Blog Markdown (.md)",
        data=markdown_content,
        file_name=filename,
        mime="text/markdown",
        use_container_width=True
    )

    sections = doc.get("sections", []) if doc else []

    if sections and active_ws:
        st.markdown("### ✏️ Section-Level Editor")
        st.caption("Expand any section below to edit its content using AI.")

        for sec in sorted(sections, key=lambda s: s.get("order", 1)):
            sec_id = sec.get("id")
            sec_title = sec.get("title") or f"Section {sec.get('order')}"
            sec_content = sec.get("content", "")

            with st.expander(f"📌 {sec_title}", expanded=False):
                st.markdown(sec_content)
                st.markdown("---")
                st.markdown("**Edit Section**")

                with st.form(key=f"edit_form_{sec_id}"):
                    col1, col2 = st.columns([1, 2])
                    with col1:
                        operation = st.selectbox(
                            "Operation",
                            ["IMPROVE", "EXPAND", "SHORTEN", "REWRITE", "CUSTOM"],
                            key=f"op_{sec_id}"
                        )
                    with col2:
                        instruction = st.text_input(
                            "Custom Instruction (Optional)",
                            placeholder="e.g. Add Python code examples or make technical",
                            key=f"inst_{sec_id}"
                        )

                    submit_edit = st.form_submit_button("✨ Apply Section Edit", use_container_width=True)

                if submit_edit:
                    try:
                        st.session_state.is_loading = True
                        ws_service = FrontendWorkspaceService()
                        result = ws_service.edit_section(
                            workspace_id=active_ws["id"],
                            section_id=sec_id,
                            operation=operation,
                            instruction=instruction
                        )
                        # Fetch updated workspace
                        updated_ws = ws_service.get_workspace(active_ws["id"])
                        st.session_state.active_workspace = updated_ws
                        st.session_state.blog_markdown = updated_ws.get("document", {}).get("rendered_content", "")
                        st.success(f"Updated '{sec_title}' successfully!")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Failed to edit section: {exc}")
                    finally:
                        st.session_state.is_loading = False

        st.markdown("### Full Rendered Document")
        st.markdown(markdown_content)

        # Document Revision History Expander
        try:
            ws_service = FrontendWorkspaceService()
            versions = ws_service.get_document_versions(active_ws["id"])
            if versions:
                with st.expander("📜 Revision History (RF8 Persistence)", expanded=False):
                    st.caption("Each blog generation and section edit snapshot is saved in `document_versions`.")
                    for v in versions:
                        st.markdown(f"**Revision #{v.get('version_number', 1)}** — `{v.get('created_at', '')}`")
        except Exception:
            pass
    else:
        # Fallback to plain markdown viewer if no structured sections
        with st.container():
            st.markdown(markdown_content)
