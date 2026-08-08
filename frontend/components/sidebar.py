import streamlit as st
from frontend.api import APIClient

api = APIClient()


def render_sidebar():
    """Renders simple sidebar with workspace creation, workspace selection, and blog navigation."""
    with st.sidebar:
        st.title("🤖 AI Blog Agent")
        st.caption("Workspace & Blog Hub")
        st.markdown("---")

        st.subheader("System Status")
        is_healthy = api.check_health()
        if is_healthy:
            st.success("🟢 Backend Connected")
        else:
            st.error("🔴 Backend Disconnected")

        st.markdown("---")

        st.subheader("Create Workspace")
        with st.form("create_workspace_form", clear_on_submit=True):
            ws_name_input = st.text_input("Workspace Name", placeholder="e.g. AI Research")
            create_submitted = st.form_submit_button("➕ Create Workspace", use_container_width=True)

        if create_submitted:
            if ws_name_input and ws_name_input.strip():
                try:
                    new_ws = api.create_workspace(ws_name_input.strip())
                    st.session_state.active_workspace_id = new_ws["workspace_id"]
                    st.session_state.active_blog_id = None
                    st.session_state.active_blog = None
                    st.success(f"Created workspace: '{new_ws['workspace_name']}'")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Failed to create workspace: {exc}")
            else:
                st.error("Workspace Name cannot be empty.")

        st.markdown("---")

        st.subheader("Workspaces")
        try:
            workspaces = api.list_workspaces()
        except Exception:
            workspaces = []

        if not workspaces:
            st.caption("No workspaces yet. Create one above.")
            return

        for ws in workspaces:
            ws_id = ws["workspace_id"]
            ws_name = ws["workspace_name"]
            is_active_ws = (ws_id == st.session_state.get("active_workspace_id"))

            expander_title = f"{'⭐ ' if is_active_ws else ''}📁 {ws_name}"
            with st.expander(expander_title, expanded=is_active_ws):
                if not is_active_ws:
                    if st.button("Select Workspace", key=f"select_ws_{ws_id}", use_container_width=True):
                        st.session_state.active_workspace_id = ws_id
                        st.session_state.active_blog_id = None
                        st.session_state.active_blog = None
                        st.rerun()

                confirm_ws_key = f"confirm_delete_ws_{ws_id}"
                if st.session_state.get(confirm_ws_key):
                    st.warning(f'Delete workspace "{ws_name}"?')
                    col_cancel, col_delete = st.columns(2)
                    with col_cancel:
                        if st.button("Cancel", key=f"cancel_ws_{ws_id}", use_container_width=True):
                            st.session_state[confirm_ws_key] = False
                            st.rerun()
                    with col_delete:
                        if st.button("Delete", key=f"confirm_del_ws_{ws_id}", use_container_width=True, type="primary"):
                            try:
                                api.delete_workspace(ws_id)
                                if st.session_state.get("active_workspace_id") == ws_id:
                                    st.session_state.active_workspace_id = None
                                    st.session_state.active_blog_id = None
                                    st.session_state.active_blog = None
                                st.session_state[confirm_ws_key] = False
                                st.success(f"Deleted workspace '{ws_name}'")
                                st.rerun()
                            except Exception as exc:
                                st.error(f"Failed to delete workspace: {exc}")
                else:
                    if st.button("🗑️ Delete Workspace", key=f"del_ws_{ws_id}", use_container_width=True, type="secondary"):
                        st.session_state[confirm_ws_key] = True
                        st.rerun()

                if is_active_ws:
                    try:
                        blogs = api.list_blogs(ws_id)
                    except Exception:
                        blogs = []

                    if blogs:
                        st.caption("Blogs:")
                        for b in blogs:
                            b_id = b["blog_id"]
                            b_title = b.get("title") or "Untitled Blog"
                            is_active_b = (b_id == st.session_state.get("active_blog_id"))
                            b_label = f"{'🟢 ' if is_active_b else ''}📄 {b_title}"

                            col_blog, col_del = st.columns([3, 1])
                            with col_blog:
                                if st.button(b_label, key=f"blog_btn_{ws_id}_{b_id}", use_container_width=True):
                                    st.session_state.active_workspace_id = ws_id
                                    st.session_state.active_blog_id = b_id
                                    try:
                                        full_blog = api.get_blog(ws_id, b_id)
                                        st.session_state.active_blog = full_blog
                                    except Exception as exc:
                                        st.error(f"Failed to load blog: {exc}")
                                    st.rerun()
                            with col_del:
                                confirm_blog_key = f"confirm_delete_blog_{ws_id}_{b_id}"
                                if st.session_state.get(confirm_blog_key):
                                    st.warning("Delete this blog?")
                                    if st.button("Cancel", key=f"cancel_blog_{ws_id}_{b_id}"):
                                        st.session_state[confirm_blog_key] = False
                                        st.rerun()
                                    if st.button("Delete", key=f"confirm_del_blog_{ws_id}_{b_id}", type="primary"):
                                        try:
                                            api.delete_blog(ws_id, b_id)
                                            if st.session_state.get("active_blog_id") == b_id:
                                                st.session_state.active_blog_id = None
                                                st.session_state.active_blog = None
                                            st.session_state[confirm_blog_key] = False
                                            st.success(f"Deleted blog '{b_title}'")
                                            st.rerun()
                                        except Exception as exc:
                                            st.error(f"Failed to delete blog: {exc}")
                                elif st.button("🗑️", key=f"del_blog_{ws_id}_{b_id}", help="Delete this blog"):
                                    st.session_state[confirm_blog_key] = True
                                    st.rerun()
                    else:
                        st.caption("No blogs generated yet in this workspace.")
