import streamlit as st
from typing import Optional, Dict, Any
from pydantic import BaseModel


def get_attr(obj: Any, key: str, default: Any = None) -> Any:
    """Universally retrieves key/attribute from dict, Pydantic model, or custom object without raising AttributeError."""
    if obj is None:
        return default
    if isinstance(obj, dict):
        val = obj.get(key)
        return val if val is not None else default
    if hasattr(obj, key):
        val = getattr(obj, key)
        return val if val is not None else default
    if hasattr(obj, "get") and callable(getattr(obj, "get")):
        try:
            val = obj.get(key)
            return val if val is not None else default
        except Exception:
            pass
    return default


def to_dict(obj: Any) -> Optional[Dict[str, Any]]:
    """Universally converts dict, Pydantic model, or custom object to standard dictionary."""
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "model_dump") and callable(getattr(obj, "model_dump")):
        try:
            return obj.model_dump(mode="json")
        except Exception:
            pass
    if hasattr(obj, "dict") and callable(getattr(obj, "dict")):
        try:
            return obj.dict()
        except Exception:
            pass
    if hasattr(obj, "__dict__"):
        res = {}
        for k, v in obj.__dict__.items():
            if not k.startswith("_"):
                res[k] = v
        return res
    return None


def init_session_state() -> None:
    """Initializes Streamlit session state variables for V14.3 Workspace & Document Navigation."""
    if "workspaces" not in st.session_state:
        st.session_state.workspaces = []
    if "active_workspace_id" not in st.session_state:
        st.session_state.active_workspace_id = None
    if "active_workspace" not in st.session_state:
        st.session_state.active_workspace = None
    if "active_document_id" not in st.session_state:
        st.session_state.active_document_id = None
    if "query" not in st.session_state:
        st.session_state.query = ""
    if "tone" not in st.session_state:
        st.session_state.tone = "Professional"
    if "word_count" not in st.session_state:
        st.session_state.word_count = 2000
    if "target_audience" not in st.session_state:
        st.session_state.target_audience = "Software Engineers"
    if "language" not in st.session_state:
        st.session_state.language = "English"
    if "format" not in st.session_state:
        st.session_state.format = "Markdown"
    if "is_loading" not in st.session_state:
        st.session_state.is_loading = False
    if "blog_markdown" not in st.session_state:
        st.session_state.blog_markdown = None
    if "blog_title" not in st.session_state:
        st.session_state.blog_title = None
    if "execution_timeline" not in st.session_state:
        st.session_state.execution_timeline = None
    if "error" not in st.session_state:
        st.session_state.error = None


def reset_blog_state() -> None:
    """Resets blog generation state."""
    st.session_state.blog_markdown = None
    st.session_state.blog_title = None
    st.session_state.execution_timeline = None
    st.session_state.error = None


def load_workspace_document(workspace: Any) -> None:
    """Populates session state with active document details from workspace dict/model."""
    ws_dict = to_dict(workspace) or workspace
    if not ws_dict:
        return

    st.session_state.active_workspace_id = get_attr(ws_dict, "id")
    st.session_state.active_workspace = ws_dict

    doc = get_attr(ws_dict, "document")
    doc_dict = to_dict(doc) or doc
    if doc_dict:
        st.session_state.active_document_id = get_attr(doc_dict, "id")
        st.session_state.blog_markdown = get_attr(doc_dict, "rendered_content", "")
        
        state_data = get_attr(doc_dict, "state")
        if state_data:
            bp = get_attr(state_data, "blueprint")
            if bp and get_attr(bp, "title"):
                st.session_state.blog_title = get_attr(bp, "title")
            else:
                st.session_state.blog_title = get_attr(ws_dict, "title", "Untitled Document")

            metadata = get_attr(state_data, "metadata")
            if metadata and get_attr(metadata, "execution_timeline"):
                st.session_state.execution_timeline = get_attr(metadata, "execution_timeline")
        else:
            st.session_state.blog_title = get_attr(ws_dict, "title", "Untitled Document")
    else:
        st.session_state.active_document_id = None
        st.session_state.blog_markdown = None
        st.session_state.blog_title = None
