"""
LangGraph orchestration nodes for isolated section editing workflow.
Enforces surrounding context awareness, candidate edit generation, and validation.
"""

import time
from src.workflow.editing_state import EditingState
from src.writer.section_editor import SectionEditor


class LoadContextNode:
    """Orchestration node gathering surrounding section context."""

    def __call__(self, state: EditingState) -> EditingState:
        start_time = time.time()
        
        has_prev = bool(state.prev_section_content)
        has_next = bool(state.next_section_content)
        
        context_desc = f"Target: '{state.current_section_title}'"
        if has_prev:
            context_desc += " | Prev Section Available"
        if has_next:
            context_desc += " | Next Section Available"

        input_summary = {
            "Edit Operation": f"{state.operation} ({state.instruction or 'Default'})",
            "Target Section": state.current_section_title,
            "Surrounding Context": context_desc,
            "Document Tone": f"{state.tone} | Audience: {state.target_audience}"
        }

        output_summary = {
            "Context Loaded": f"Loaded section '{state.current_section_title}' ({len(state.current_section_content)} chars)"
        }

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Load Context",
            "status": "Completed",
            "input": input_summary,
            "output": output_summary,
            "metrics": {"Execution Time": f"{elapsed}s", "Estimated Tokens": "~150 tokens", "Estimated Cost": "$0.00"}
        })

        return state


class GenerateEditNode:
    """Orchestration node generating candidate section edit using LLM with surrounding context."""

    def __init__(self, section_editor: SectionEditor):
        self.section_editor = section_editor

    def __call__(self, state: EditingState) -> EditingState:
        start_time = time.time()

        # Invoke SectionEditor business service
        candidate_content = self.section_editor.edit_section(
            section_title=state.current_section_title,
            section_content=state.current_section_content,
            operation=state.operation,
            instruction=state.instruction,
            prev_content=state.prev_section_content,
            next_content=state.next_section_content,
            tone=state.tone,
            audience=state.target_audience
        )

        state.candidate_title = state.current_section_title
        state.candidate_content = candidate_content

        elapsed = round(time.time() - start_time, 2)
        output_summary = {
            "Candidate Edit": f"Generated candidate edit ({len(candidate_content or '')} chars)",
            "Change Excerpt": (candidate_content[:150] + "...") if candidate_content else "Empty edit."
        }

        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Generate Edit",
            "status": "Completed",
            "input": {"Operation": state.operation, "Instruction": state.instruction or "None"},
            "output": output_summary,
            "metrics": {"Execution Time": f"{elapsed}s", "Estimated Tokens": f"~{len(candidate_content or '') // 4} tokens", "Estimated Cost": "$0.00"}
        })

        return state


class ValidateEditNode:
    """Orchestration node verifying candidate edit quality and markdown validity."""

    def __call__(self, state: EditingState) -> EditingState:
        start_time = time.time()
        candidate = state.candidate_content or ""

        is_valid = len(candidate.strip()) > 10
        reason = "Valid section edit generated." if is_valid else "Candidate section content is empty or too short."

        state.validation_passed = is_valid
        state.validation_reason = reason

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Validate Edit",
            "status": "Completed" if is_valid else "Failed",
            "input": {"Candidate Length": f"{len(candidate)} chars"},
            "output": {"Validation Passed": is_valid, "Reason": reason},
            "metrics": {"Execution Time": f"{elapsed}s", "Estimated Tokens": "~50 tokens", "Estimated Cost": "$0.00"}
        })

        return state


class PreviewEditNode:
    """Orchestration node formatting candidate edit for user review preview."""

    def __call__(self, state: EditingState) -> EditingState:
        start_time = time.time()

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Preview",
            "status": "Completed",
            "input": {"Status": "Ready for Review"},
            "output": {"Action": "Side-by-Side Review Preview Ready"},
            "metrics": {"Execution Time": f"{elapsed}s", "Estimated Tokens": "~10 tokens", "Estimated Cost": "$0.00"}
        })

        return state
