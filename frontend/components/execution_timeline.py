"""
Execution Timeline component for Streamlit frontend.
Renders node-level execution progress, Layer 1 & Layer 2 Workflow Integrity status, structured error cards, and expandable input/output summaries.
"""

from typing import List, Dict, Any, Optional
import streamlit as st


ALL_NODES = ["Research", "Planning", "Writing", "Assembly", "Validation", "Repair", "Persistence"]


def render_execution_timeline(
    timeline: Optional[List[Dict[str, Any]]] = None,
    is_running: bool = False,
    active_milestone: Optional[str] = None
):
    """Renders the interactive LangGraph Execution Timeline in Streamlit with Layer 1 integrity & error cards."""
    st.markdown("### ⏱️ LangGraph Execution Timeline & Workflow Integrity")

    if not timeline and not is_running:
        st.info("No active execution timeline to display.")
        return

    completed_nodes = {entry["node"]: entry for entry in (timeline or [])}
    has_failed_node = any(entry.get("status") == "Failed" for entry in (timeline or []))

    for idx, node_name in enumerate(ALL_NODES):
        if node_name in completed_nodes:
            entry = completed_nodes[node_name]
            node_status = entry.get("status", "Completed")
            metrics = entry.get("metrics", {})
            time_str = metrics.get("Execution Time", "N/A")
            token_str = metrics.get("Estimated Tokens", "N/A")
            cost_str = metrics.get("Estimated Cost", "$0.00")

            if node_status == "Failed":
                err = entry.get("error_details", {}) or {}
                reason = err.get("reason", "Unknown execution error.")
                expected = err.get("expected", "Valid node output")
                received = err.get("received", "Invalid node output")
                action = err.get("suggested_action", "Retry generation")

                label = f"❌ **{node_name} Node** — FAILED ({time_str})"
                with st.expander(label, expanded=True):
                    st.error(f"### ❌ {node_name} Failed")
                    st.markdown(f"- **Reason:** `{reason}`")
                    st.markdown(f"- **Expected:** `{expected}`")
                    st.markdown(f"- **Received:** `{received}`")
                    st.markdown(f"- **Suggested Action:** 💡 `{action}`")
                    st.markdown("---")
                    st.caption("Workflow execution halted immediately to prevent invalid state propagation.")

            else:
                label = f"✓ **{node_name} Node** — Completed ({time_str})"
                with st.expander(label, expanded=False):
                    # Display Granular Metrics Header
                    m_col1, m_col2, m_col3 = st.columns(3)
                    with m_col1:
                        st.metric("⏱️ Execution Time", time_str)
                    with m_col2:
                        st.metric("🔢 Est. Tokens", token_str)
                    with m_col3:
                        st.metric("💰 Est. Cost", cost_str)

                    st.markdown("---")

                    col_in, col_out = st.columns(2)

                    # Render Input Summary
                    with col_in:
                        st.markdown("##### 📥 Input")
                        inputs = entry.get("input", {})
                        if isinstance(inputs, dict):
                            for k, v in inputs.items():
                                if isinstance(v, list):
                                    st.markdown(f"**{k}:**")
                                    for item in v:
                                        st.markdown(f"- `{item}`")
                                else:
                                    st.markdown(f"**{k}:** `{v}`")
                        else:
                            st.write(inputs)

                    # Render Output Summary
                    with col_out:
                        st.markdown("##### 📤 Output")
                        outputs = entry.get("output", {})
                        if isinstance(outputs, dict):
                            for k, v in outputs.items():
                                if isinstance(v, list):
                                    st.markdown(f"**{k}:**")
                                    for item in v:
                                        st.markdown(f"- `{item}`")
                                else:
                                    st.markdown(f"**{k}:** `{v}`")
                        else:
                            st.write(outputs)

        elif is_running and not has_failed_node:
            # Check if this is the active executing node (first uncompleted node)
            first_uncompleted = next((n for n in ALL_NODES if n not in completed_nodes), None)
            if node_name == first_uncompleted:
                milestone_text = active_milestone or f"Processing {node_name} node..."
                st.markdown(f"⟳ **{node_name} Node** — *Executing...*\n> 💡 **Progress Milestone:** `{milestone_text}`")
            else:
                st.markdown(f"○ **{node_name} Node** — *Pending*")
        elif not has_failed_node:
            st.markdown(f"✓ **{node_name} Node** — Completed")
        else:
            st.markdown(f"🚫 **{node_name} Node** — *Skipped (Workflow Halted)*")
