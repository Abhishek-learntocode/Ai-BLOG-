import streamlit as st
from frontend.services.workspace_service import FrontendWorkspaceService
from frontend.utils.session import to_dict, get_attr


def render_blog_viewer():
    """Renders V14.4 polished document viewer with side-by-side Accept/Reject AI editing preview and Version Rollback."""
    if st.session_state.error:
        st.error(f"❌ Error: {st.session_state.error}")
        return

    active_ws = st.session_state.get("active_workspace")
    doc = get_attr(active_ws, "document")
    markdown_content = get_attr(doc, "rendered_content") or st.session_state.blog_markdown

    # Initialize preview state dictionary in session state
    if "editing_preview" not in st.session_state:
        st.session_state.editing_preview = {}

    # 1. Global Empty State
    if not active_ws:
        st.info("👋 **Welcome to AI Blog Agent**\n\nNo document selected. Select an existing workspace from the sidebar or create a new one.")
        return

    ws_title = get_attr(active_ws, "title", "Untitled Workspace")

    # 2. Workspace Empty State
    if not markdown_content and not doc:
        with st.container():
            st.markdown(f"### 👋 Welcome to `{ws_title}`")
            st.info("No blogs exist yet in this workspace. Enter a topic above and click **🚀 Generate Blog** to create your first document!")
        return

    # 3. Document Header & Metadata
    st.markdown("---")
    doc_title = st.session_state.blog_title or ws_title
    st.subheader(f"📖 {doc_title}")

    gen_time = str(get_attr(doc, "generated_at", "N/A"))[:19]
    word_count = len(markdown_content.split()) if markdown_content else 0
    read_time = f"{max(word_count // 200, 1)} mins read"
    status_str = get_attr(active_ws, "status", "READY")

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.metric("📅 Generated", gen_time)
    with col_m2:
        st.metric("📝 Word Count", f"{word_count} words")
    with col_m3:
        st.metric("⏱️ Read Time", read_time)
    with col_m4:
        st.metric("⚡ Status", status_str)

    st.markdown("---")

    # Download Button
    file_slug = "".join([c if c.isalnum() else "_" for c in (st.session_state.query or doc_title).lower()]).strip("_")[:30]
    filename = f"{file_slug}.md"

    st.download_button(
        label="📥 Download Blog Markdown (.md)",
        data=markdown_content,
        file_name=filename,
        mime="text/markdown",
        use_container_width=True
    )

    sections = get_attr(doc, "sections", []) or []

    # 4. V14.4 Context-Aware AI Section Editor & Side-by-Side Accept/Reject Preview
    if sections and active_ws:
        st.markdown("### ✏️ Context-Aware AI Section Editor")
        st.caption("Editing uses surrounding section context (prev/next sections). Candidates are previewed before acceptance.")

        for sec in sorted(sections, key=lambda s: get_attr(s, "order", 1)):
            sec_id = get_attr(sec, "id")
            sec_title = get_attr(sec, "title") or f"Section {get_attr(sec, 'order')}"
            sec_content = get_attr(sec, "content", "")

            with st.expander(f"📌 {sec_title}", expanded=False):
                st.markdown(sec_content)
                st.markdown("---")

                # If candidate edit preview exists for this section, display Side-by-Side Review Card
                if sec_id in st.session_state.editing_preview:
                    candidate_text = st.session_state.editing_preview[sec_id]

                    st.info("### 🔎 AI Candidate Edit Preview — Ready for Review")
                    st.caption("Review the side-by-side comparison below. Click **Accept** to apply or **Reject** to discard.")

                    col_orig, col_cand = st.columns(2)
                    with col_orig:
                        st.markdown("##### 📄 Original Content")
                        st.code(sec_content, language="markdown")
                    with col_cand:
                        st.markdown("##### ✨ AI Candidate Suggestion")
                        st.code(candidate_text, language="markdown")

                    col_acc, col_rej, col_reg = st.columns(3)
                    with col_acc:
                        if st.button("✅ Accept Edit", key=f"accept_{sec_id}", use_container_width=True):
                            try:
                                ws_service = FrontendWorkspaceService()
                                updated_ws = ws_service.accept_section_edit(
                                    workspace_id=get_attr(active_ws, "id"),
                                    section_id=sec_id,
                                    candidate_content=candidate_text
                                )
                                st.session_state.active_workspace = updated_ws
                                del st.session_state.editing_preview[sec_id]
                                st.success("Accepted! New document version created.")
                                st.rerun()
                            except Exception as exc:
                                st.error(f"Failed to accept edit: {exc}")

                    with col_rej:
                        if st.button("❌ Reject Edit", key=f"reject_{sec_id}", use_container_width=True):
                            del st.session_state.editing_preview[sec_id]
                            st.info("Edit discarded. Document remains unchanged.")
                            st.rerun()

                    with col_reg:
                        if st.button("🔄 Regenerate Edit", key=f"regen_{sec_id}", use_container_width=True):
                            del st.session_state.editing_preview[sec_id]
                            st.rerun()

                else:
                    # Edit Request Form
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
                                placeholder="e.g. Add technical details or code examples",
                                key=f"inst_{sec_id}"
                            )

                        submit_edit = st.form_submit_button("✨ Preview AI Edit", use_container_width=True)

                    if submit_edit:
                        try:
                            ws_service = FrontendWorkspaceService()
                            state_res = ws_service.preview_section_edit(
                                workspace_id=get_attr(active_ws, "id"),
                                section_id=sec_id,
                                operation=operation,
                                instruction=instruction
                            )
                            val_passed = get_attr(state_res, "validation_passed") if hasattr(state_res, "validation_passed") else state_res.get("validation_passed")
                            cand_content = get_attr(state_res, "candidate_content") if hasattr(state_res, "candidate_content") else state_res.get("candidate_content")
                            if val_passed and cand_content:
                                st.session_state.editing_preview[sec_id] = cand_content
                                st.rerun()
                            else:
                                reason = get_attr(state_res, "validation_reason") if hasattr(state_res, "validation_reason") else (state_res.get("validation_reason") if isinstance(state_res, dict) else "Unable to initialize editing session.")
                                st.error(f"### ❌ Failed to Generate Preview\n- **Reason:** `{reason}`\n- **Suggested Action:** 💡 Retry generation")
                        except Exception as exc:
                            st.error(f"### ❌ Failed to Generate Preview\n- **Reason:** `{exc}`\n- **Suggested Action:** 💡 Retry generation")

        st.markdown("### 📄 Full Rendered Document")
        st.markdown(markdown_content)

        # 5. Document Revision History & Rollback UI
        try:
            ws_service = FrontendWorkspaceService()
            versions = ws_service.get_document_versions(get_attr(active_ws, "id"))
            if versions:
                with st.expander(f"📜 Revision History ({len(versions)} Versions)", expanded=False):
                    st.caption("Each accepted edit or generation creates a version snapshot. Click **Restore Version** to rollback.")
                    for v in versions:
                        v_num = get_attr(v, "version_number", 1)
                        v_time = str(get_attr(v, "created_at", ""))[:19]
                        col_v1, col_v2 = st.columns([3, 1])
                        with col_v1:
                            st.markdown(f"**Revision #{v_num}** — `{v_time}`")
                        with col_v2:
                            if st.button(f"⏪ Restore #{v_num}", key=f"restore_v_{v_num}"):
                                try:
                                    ws_service = FrontendWorkspaceService()
                                    updated_ws = ws_service.rollback_version(get_attr(active_ws, "id"), v_num)
                                    st.session_state.active_workspace = updated_ws
                                    st.success(f"Restored Revision #{v_num} into a new latest version!")
                                    st.rerun()
                                except Exception as exc:
                                    st.error(f"Rollback failed: {exc}")
        except Exception:
            pass
    else:
        with st.container():
            st.markdown(markdown_content)
