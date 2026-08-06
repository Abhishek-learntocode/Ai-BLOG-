import streamlit as st
from typing import Dict, Any, List


def render_trace_dashboard(report_data: Dict[str, Any]):
    """Renders the Version 9 Hierarchical Execution Trace Dashboard in Streamlit UI."""
    if not report_data:
        return

    st.markdown("### 🌲 Hierarchical Execution Trace Dashboard")

    trace_data = report_data.get("trace", {})
    operations: List[Dict[str, Any]] = trace_data.get("operations", []) if trace_data else []

    # 1. Summary Metrics
    perf = report_data.get("performance", {})
    llm = report_data.get("llm_usage", {})
    res = report_data.get("research", {})
    gen = report_data.get("generation", {})

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Trace Latency", f"{perf.get('total_latency', 0.0)}s")
        st.metric("Research Latency", f"{perf.get('research_latency', 0.0)}s")
    with col2:
        st.metric("Planner Latency", f"{perf.get('planner_latency', 0.0)}s")
        st.metric("Writer Latency", f"{perf.get('writer_latency', 0.0)}s")
    with col3:
        st.metric("Total LLM Tokens", f"{llm.get('total_tokens', 0)}")
        st.metric("Est. Cost (USD)", f"${llm.get('estimated_cost', 0.0):.2f}")
    with col4:
        st.metric("Docs Retrieved", f"{res.get('documents_retrieved', 0)}")
        st.metric("Sections Generated", f"{gen.get('sections_generated', 0)} / {gen.get('sections_planned', 0)}")

    st.markdown("---")
    st.markdown("#### 🌳 Hierarchical Operation Tree")

    if not operations:
        st.info("No trace operations recorded.")
        return

    # Build parent-child tree mapping
    parent_map: Dict[str, List[Dict[str, Any]]] = {}
    root_ops: List[Dict[str, Any]] = []

    for op in operations:
        pid = op.get("parent_id")
        if not pid:
            root_ops.append(op)
        else:
            if pid not in parent_map:
                parent_map[pid] = []
            parent_map[pid].append(op)

    def render_op_node(op: Dict[str, Any], indent_level: int = 0):
        op_id = op.get("id")
        name = op.get("name")
        stage = op.get("stage")
        duration = op.get("duration", 0.0)
        status = op.get("status", "success")
        metadata = op.get("metadata", {})

        icon = "🟢" if status == "success" else "🔴"
        prefix = "└─ " if indent_level > 0 else ""
        indent_space = "&nbsp;" * (indent_level * 4)

        header_text = f"{icon} **[{stage}]** `{name}` — **{duration}s** ({status})"
        
        children = parent_map.get(op_id, [])
        if children or metadata:
            with st.expander(f"[{stage}] {name} ({duration}s)", expanded=(indent_level == 0)):
                st.write(f"**Operation ID:** `{op_id}` | **Parent ID:** `{op.get('parent_id')}`")
                st.write(f"**Duration:** `{duration}s` | **Status:** `{status}`")
                if metadata:
                    st.json(metadata)

                if children:
                    st.markdown("**Sub-Operations:**")
                    for child in children:
                        render_op_node(child, indent_level + 1)
        else:
            st.markdown(f"{indent_space}{prefix}{header_text}", unsafe_allow_html=True)

    for root_op in root_ops:
        render_op_node(root_op, indent_level=0)
