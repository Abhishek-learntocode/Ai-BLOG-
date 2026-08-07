import streamlit as st
from frontend.services.workspace_service import FrontendWorkspaceService
from frontend.services.blog_service import FrontendBlogService
from frontend.utils.session import load_workspace_document, to_dict, get_attr
from frontend.config import FrontendConfig


def render_sidebar():
    """Renders Streamlit sidebar with V14.3 multi-document workspace tree navigation."""
    ws_service = FrontendWorkspaceService()
    blog_service = FrontendBlogService()

    with st.sidebar:
        st.title("🤖 AI Blog Agent")
        st.caption("Document-Centric Workspace Hub")
        st.markdown("---")

        # 1. New Workspace Creation Form
        st.subheader("📁 Workspaces & Documents")

        with st.form("create_workspace_form", clear_on_submit=True):
            new_title = st.text_input("Workspace Title", placeholder="e.g. LangGraph Architecture")
            create_btn = st.form_submit_button("➕ New Workspace", use_container_width=True)

        if create_btn:
            try:
                created = ws_service.create_workspace(title=new_title.strip() if new_title else None)
                created_dict = to_dict(created) or created
                st.session_state.active_workspace_id = get_attr(created_dict, "id")
                st.session_state.active_workspace = created_dict
                load_workspace_document(created_dict)
                st.success(f"Created '{get_attr(created_dict, 'title')}'")
                st.rerun()
            except Exception as exc:
                st.error(f"Failed to create workspace: {exc}")

        st.markdown("---")

        # 2. Fetch Workspaces List
        try:
            raw_workspaces = ws_service.list_workspaces()
            workspaces = [to_dict(w) or w for w in raw_workspaces]
            st.session_state.workspaces = workspaces
        except Exception:
            workspaces = st.session_state.workspaces or []

        # Create default workspace if none exist
        if not workspaces:
            try:
                default_ws = to_dict(ws_service.create_workspace("Default Workspace")) or {}
                workspaces = [default_ws]
                st.session_state.workspaces = workspaces
                st.session_state.active_workspace_id = get_attr(default_ws, "id")
                st.session_state.active_workspace = default_ws
                load_workspace_document(default_ws)
            except Exception:
                pass

        # Set default active workspace if not assigned
        if workspaces and (not st.session_state.active_workspace_id or st.session_state.active_workspace_id not in [get_attr(w, "id") for w in workspaces]):
            st.session_state.active_workspace_id = get_attr(workspaces[0], "id")
            st.session_state.active_workspace = workspaces[0]
            load_workspace_document(workspaces[0])

        # 3. Render Hierarchical Tree Navigation (📁 Workspace -> 📄 Independent Documents List)
        for ws in workspaces:
            ws_id = get_attr(ws, "id")
            ws_title = get_attr(ws, "title", "Untitled Workspace")
            is_active_ws = (ws_id == st.session_state.active_workspace_id)

            # Get document collection for workspace
            docs = get_attr(ws, "documents", [])
            if not docs and get_attr(ws, "document"):
                docs = [get_attr(ws, "document")]

            expander_title = f"{'⭐ ' if is_active_ws else ''}📁 {ws_title} ({len(docs)})"

            with st.expander(expander_title, expanded=is_active_ws):
                # Select Workspace Button
                if not is_active_ws:
                    if st.button(f"Open Workspace", key=f"select_ws_{ws_id}", use_container_width=True):
                        st.session_state.active_workspace_id = ws_id
                        try:
                            full_ws = ws_service.get_workspace(ws_id)
                            st.session_state.active_workspace = to_dict(full_ws) or full_ws
                            load_workspace_document(st.session_state.active_workspace)
                        except Exception:
                            st.session_state.active_workspace = ws
                        st.rerun()

                # Render nested independent blog documents list
                if docs:
                    for doc_item in docs:
                        doc_id = get_attr(doc_item, "id")
                        doc_title = get_attr(doc_item, "title", ws_title)
                        state_data = get_attr(doc_item, "state")
                        if state_data:
                            bp = get_attr(state_data, "blueprint")
                            if bp and get_attr(bp, "title"):
                                doc_title = get_attr(bp, "title")

                        is_doc_active = is_active_ws and (doc_id == st.session_state.get("active_document_id"))
                        doc_label = f"{'🟢 ' if is_doc_active else ''}📄 {doc_title[:26]}"

                        if st.button(doc_label, key=f"doc_btn_{ws_id}_{doc_id}", use_container_width=True):
                            st.session_state.active_workspace_id = ws_id
                            st.session_state.active_document_id = doc_id
                            try:
                                full_ws = to_dict(ws_service.get_workspace(ws_id)) or ws
                                if isinstance(full_ws, dict):
                                    full_ws["document"] = doc_item
                                st.session_state.active_workspace = full_ws
                                load_workspace_document(full_ws)
                            except Exception:
                                pass
                            st.rerun()
                else:
                    st.caption("📄 No blogs generated yet.")

                st.markdown("---")
                # Delete Workspace Button
                if st.button("🗑️ Delete Workspace", key=f"del_ws_{ws_id}", use_container_width=True):
                    try:
                        ws_service.delete_workspace(ws_id)
                        if st.session_state.active_workspace_id == ws_id:
                            st.session_state.active_workspace_id = None
                            st.session_state.active_workspace = None
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Delete failed: {exc}")

        st.markdown("---")

        # 4. System Status
        st.subheader("System Status")
        is_healthy = blog_service.check_backend_health()

        if is_healthy:
            st.success("🟢 Backend Connected (`healthy`)")
        else:
            st.error("🔴 Backend Disconnected")
            st.caption(f"Target URL: `{FrontendConfig.BACKEND_URL}`")

        st.markdown("---")
        st.subheader("Features")
        st.markdown(
            "- **Multi-Document Support**: Workspaces own multiple blogs\n"
            "- **Smart Topic Detection**: Topic matching creates versions\n"
            "- **Hierarchical Tree**: Expandable workspace documents\n"
            "- **V14.4 Editing**: Stateless preview & Accept/Reject"
        )
