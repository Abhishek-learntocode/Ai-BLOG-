import streamlit as st
from frontend.services.workspace_service import FrontendWorkspaceService
from frontend.services.blog_service import FrontendBlogService
from frontend.config import FrontendConfig


def render_sidebar():
    """Renders Streamlit sidebar with multi-workspace navigation and backend status."""
    ws_service = FrontendWorkspaceService()
    blog_service = FrontendBlogService()

    with st.sidebar:
        st.title("🤖 AI Blog Agent")
        st.caption("Version 9.0 - Multi-Workspace Domain")
        st.markdown("---")

        # Workspace Management Section
        st.subheader("📁 Workspaces")
        
        # Form to create new workspace
        with st.form("create_workspace_form", clear_on_submit=True):
            new_title = st.text_input("Workspace Title", placeholder="e.g. LangGraph Deep Dive")
            create_btn = st.form_submit_button("➕ New Workspace", use_container_width=True)

        if create_btn:
            try:
                created = ws_service.create_workspace(title=new_title.strip() if new_title else None)
                st.session_state.active_workspace_id = created["id"]
                st.session_state.active_workspace = created
                st.success(f"Created '{created['title']}'")
                st.rerun()
            except Exception as exc:
                st.error(f"Failed to create workspace: {exc}")

        # Load & display existing workspaces
        try:
            workspaces = ws_service.list_workspaces()
            st.session_state.workspaces = workspaces
        except Exception:
            workspaces = st.session_state.workspaces or []

        if not workspaces:
            # Create a default workspace if none exist
            try:
                default_ws = ws_service.create_workspace("Default Workspace")
                workspaces = [default_ws]
                st.session_state.workspaces = workspaces
                st.session_state.active_workspace_id = default_ws["id"]
                st.session_state.active_workspace = default_ws
            except Exception:
                pass

        if workspaces:
            ws_options = {ws["id"]: f"{'📝' if ws.get('document') else '📂'} {ws['title']}" for ws in workspaces}
            ws_ids = list(ws_options.keys())

            # Set default active workspace if not selected
            if not st.session_state.active_workspace_id or st.session_state.active_workspace_id not in ws_ids:
                st.session_state.active_workspace_id = ws_ids[0]

            selected_id = st.radio(
                "Select Active Workspace",
                options=ws_ids,
                format_func=lambda wid: ws_options[wid],
                index=ws_ids.index(st.session_state.active_workspace_id) if st.session_state.active_workspace_id in ws_ids else 0,
                key="workspace_selector"
            )

            if selected_id != st.session_state.active_workspace_id:
                st.session_state.active_workspace_id = selected_id
                try:
                    st.session_state.active_workspace = ws_service.get_workspace(selected_id)
                except Exception:
                    pass
                st.rerun()

            # Delete active workspace button
            if st.button("🗑️ Delete Selected Workspace", use_container_width=True):
                try:
                    ws_service.delete_workspace(st.session_state.active_workspace_id)
                    st.session_state.active_workspace_id = None
                    st.session_state.active_workspace = None
                    st.rerun()
                except Exception as exc:
                    st.error(f"Failed to delete workspace: {exc}")

        st.markdown("---")

        # System Status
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
            "- **Multi-Workspace**: Session isolation & persistence\n"
            "- **Document Domain**: Workspace owns generated blog artifact\n"
            "- **Blog Config**: Tone, Word Count, Audience, Lang, Format\n"
            "- **REST Architecture**: FastAPI & Pydantic V9"
        )
