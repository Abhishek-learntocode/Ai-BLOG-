import time
import logging
from typing import Optional, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph

from src.models.domain import EditingState, Blog, BlogSection
from src.services.blog import BlogService, SectionEditor, BlogValidator, BlogNotFoundError, WorkspaceMismatchError
from src.logging_config import get_run_logger

logger = logging.getLogger(__name__)


class LoadBlogContextNode:
    """Orchestration node loading existing Blog and target Section via BlogService."""

    def __init__(self, blog_service: Optional[BlogService] = None):
        self.blog_service = blog_service

    def __call__(self, state: EditingState) -> EditingState:
        run_log = get_run_logger(state.run_id, "editing")
        start_time = time.time()
        run_log.info(f"load | START blog_id={state.blog_id} section_id={state.section_id}")

        if not self.blog_service or not state.workspace_id or not state.blog_id:
            state.validation_passed = False
            state.validation_reason = "Missing workspace_id, blog_id, or BlogService."
            state.status = "failed"
            run_log.error("load | FAILED missing required context")
            run_log.warning("editing | END FAILED")
            return state

        try:
            blog = self.blog_service.get_blog(workspace_id=state.workspace_id, blog_id=state.blog_id)
            state.original_blog = blog
            state.document_title = blog.title
            state.max_word_count = getattr(blog, "max_word_count", 500) or 500
            state.min_word_count = getattr(blog, "min_word_count", 0) or 0

            # Locate target section by section_id
            sections = blog.sections
            target_idx = next(
                (i for i, s in enumerate(sections) if s.section_id == state.section_id or s.id == state.section_id),
                -1
            )

            if target_idx == -1:
                state.validation_passed = False
                state.validation_reason = f"Section with ID '{state.section_id}' not found in blog."
                state.status = "failed"
                run_log.warning(f"load | FAILED section '{state.section_id}' not found")
                run_log.warning("editing | END FAILED")
                return state

            target_sec = sections[target_idx]
            state.original_section = target_sec
            state.current_section_title = target_sec.heading
            state.current_section_content = target_sec.content
            state.prev_section_content = sections[target_idx - 1].content if target_idx > 0 else None
            state.next_section_content = sections[target_idx + 1].content if target_idx < len(sections) - 1 else None

            elapsed = round(time.time() - start_time, 2)
            run_log.info(f"load | COMPLETE section='{target_sec.heading}' elapsed={elapsed}s")
            timeline = state.metadata.setdefault("execution_timeline", [])
            timeline.append({
                "node": "Load Context",
                "status": "Completed",
                "metrics": {"Execution Time": f"{elapsed}s"}
            })

        except (BlogNotFoundError, WorkspaceMismatchError, KeyError) as err:
            state.validation_passed = False
            state.validation_reason = str(err)
            state.status = "failed"
            run_log.error(f"load | FAILED {err}")
            run_log.warning("editing | END FAILED")
        except Exception as exc:
            state.validation_passed = False
            state.validation_reason = f"Error loading blog context: {exc}"
            state.status = "failed"
            run_log.error(f"load | EXCEPTION {exc}")
            run_log.warning("editing | END FAILED")

        return state


class GenerateEditNode:
    """Orchestration node generating replacement section content using SectionEditor."""

    def __init__(self, section_editor: SectionEditor):
        self.section_editor = section_editor

    def __call__(self, state: EditingState) -> EditingState:
        run_log = get_run_logger(state.run_id, "editing")
        start_time = time.time()

        if state.status == "failed" or not state.original_section:
            return state

        effective_instruction = state.custom_prompt if (state.custom_prompt and state.custom_prompt.strip()) else None
        effective_operation = state.edit_operation.upper() if state.edit_operation else "IMPROVE"
        run_log.info(f"generate_edit | START op={effective_operation}")

        try:
            candidate_content = self.section_editor.edit_section(
                section_title=state.current_section_title,
                section_content=state.current_section_content,
                operation=effective_operation,
                instruction=effective_instruction,
                prev_content=state.prev_section_content,
                next_content=state.next_section_content,
                tone=state.tone,
                audience=state.target_audience,
                max_word_count=state.max_word_count
            )

            state.ai_generated_section_content = candidate_content
            elapsed = round(time.time() - start_time, 2)
            run_log.info(f"generate_edit | COMPLETE words={len(candidate_content.split())} elapsed={elapsed}s")

            timeline = state.metadata.setdefault("execution_timeline", [])
            timeline.append({
                "node": "Generate Edit",
                "status": "Completed",
                "metrics": {"Execution Time": f"{elapsed}s"}
            })

        except Exception as exc:
            state.validation_passed = False
            state.validation_reason = f"LLM generation failed: {exc}"
            state.status = "failed"
            run_log.error(f"generate_edit | FAILED {exc}")
            run_log.warning("editing | END FAILED")

        return state


class ValidateSectionNode:
    """Orchestration node verifying replacement section content quality and structure."""

    def __call__(self, state: EditingState) -> EditingState:
        run_log = get_run_logger(state.run_id, "editing")
        start_time = time.time()

        if state.status == "failed":
            return state

        candidate = (state.ai_generated_section_content or "").strip()
        is_valid = len(candidate) > 5 and not any(p in candidate for p in ["[Insert", "TODO", "TBD"])
        reason = "Valid replacement section generated." if is_valid else "Candidate section content is empty or contains placeholders."

        state.validation_passed = is_valid
        state.validation_reason = reason

        if not is_valid:
            state.status = "failed"
            run_log.warning(f"validate_section | FAILED reason={reason}")
            run_log.warning("editing | END FAILED")
        else:
            run_log.info("validate_section | PASSED")

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Validate Section",
            "status": "Passed" if is_valid else "Failed",
            "metrics": {"Execution Time": f"{elapsed}s"}
        })

        return state


class ReplaceAndReassembleNode:
    """Orchestration node replacing section in memory and reassembling full blog markdown (NO LLM)."""

    def __call__(self, state: EditingState) -> EditingState:
        run_log = get_run_logger(state.run_id, "editing")
        start_time = time.time()
        run_log.info("replace_reassemble | START")

        if state.status == "failed" or not state.original_blog:
            return state

        blog = state.original_blog
        updated_sections: List[BlogSection] = []
        replaced = False

        for sec in blog.sections:
            if sec.section_id == state.section_id or sec.id == state.section_id:
                # Maintain same section_id, order, and heading
                new_sec = sec.model_copy(deep=True)
                new_sec.content = state.ai_generated_section_content or sec.content
                new_sec.generated_content = new_sec.content
                updated_sections.append(new_sec)
                state.edited_section = new_sec
                replaced = True
            else:
                updated_sections.append(sec)

        if not replaced:
            state.validation_passed = False
            state.validation_reason = f"Section '{state.section_id}' replacement failed."
            state.status = "failed"
            run_log.error(f"replace_reassemble | FAILED section not found")
            run_log.warning("editing | END FAILED")
            return state

        state.edited_sections = updated_sections

        # Reassemble complete blog markdown deterministically
        body_parts = [f"## {s.heading}\n\n{s.content}" for s in updated_sections]
        state.assembled_content = f"# {blog.title}\n\n" + "\n\n".join(body_parts)

        elapsed = round(time.time() - start_time, 2)
        run_log.info(f"replace_reassemble | COMPLETE elapsed={elapsed}s")
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Replace & Reassemble",
            "status": "Completed",
            "metrics": {"Execution Time": f"{elapsed}s"}
        })

        return state


class ValidateCompleteBlogNode:
    """Orchestration node validating complete assembled blog constraints (min and max word count)."""

    def __init__(self, validator: Optional[BlogValidator] = None):
        self.validator = validator or BlogValidator()

    def __call__(self, state: EditingState) -> EditingState:
        run_log = get_run_logger(state.run_id, "editing")
        start_time = time.time()

        if state.status == "failed":
            return state

        assembled = state.assembled_content or ""
        max_limit = state.max_word_count or 500
        min_limit = state.min_word_count or 0

        passed, issues, metrics = self.validator.validate(
            assembled,
            max_word_count=max_limit,
            min_word_count=min_limit,
        )

        if any(p in assembled for p in ["[Insert", "TODO", "TBD"]):
            issues.append("Placeholders detected in reassembled blog.")
            passed = False

        total_words = metrics.get("Total Words", len(assembled.split()))
        state.validation_passed = passed

        if not passed:
            state.validation_reason = "; ".join(issues)
            state.status = "failed"
            run_log.warning(f"validate_complete | FAILED {state.validation_reason}")
            run_log.warning("editing | END FAILED")
        else:
            run_log.info(f"validate_complete | PASSED total_words={total_words}")

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Validate Complete Blog",
            "status": "Passed" if passed else "Failed",
            "metrics": {
                "Execution Time": f"{elapsed}s",
                "Total Words": total_words,
                "Min Limit": min_limit,
                "Max Limit": max_limit,
            },
        })

        return state


class PersistBlogNode:
    """Orchestration node calling BlogService.update_blog ONLY on complete validation PASS."""

    def __init__(self, blog_service: Optional[BlogService] = None):
        self.blog_service = blog_service

    def __call__(self, state: EditingState) -> EditingState:
        run_log = get_run_logger(state.run_id, "editing")
        start_time = time.time()

        if state.validation_passed and self.blog_service and state.workspace_id and state.blog_id:
            try:
                self.blog_service.update_blog(
                    workspace_id=state.workspace_id,
                    blog_id=state.blog_id,
                    content=state.assembled_content,
                    sections=state.edited_sections
                )
                state.status = "completed"
                run_log.info(f"persist_blog | COMPLETE blog_id={state.blog_id}")
                run_log.info("editing | END SUCCESS")
            except Exception as exc:
                state.validation_passed = False
                state.validation_reason = f"Error persisting blog edit: {exc}"
                state.status = "failed"
                run_log.error(f"persist_blog | FAILED {exc}")
                run_log.warning("editing | END FAILED")
        else:
            state.status = "failed"
            run_log.warning("persist_blog | SKIPPED")
            run_log.warning("editing | END FAILED")

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Persist Blog",
            "status": "Completed" if state.status == "completed" else "Failed",
            "metrics": {"Execution Time": f"{elapsed}s"}
        })

        return state


# --- Routing Functions ---

def route_after_section_validation(state: EditingState) -> str:
    """Routes to replace_and_reassemble if candidate section is valid, else halts to END."""
    if state.validation_passed and state.status != "failed":
        return "replace_and_reassemble"
    return END


def route_after_complete_validation(state: EditingState) -> str:
    """Routes to persist_blog if complete blog validation passed, else halts to END (Do NOT save)."""
    if state.validation_passed and state.status != "failed":
        return "persist_blog"
    return END


# --- Graph Builder & Compiler ---

def build_editing_graph(
    load_node: LoadBlogContextNode,
    generate_edit_node: GenerateEditNode,
    validate_section_node: ValidateSectionNode,
    replace_reassemble_node: ReplaceAndReassembleNode,
    validate_complete_node: ValidateCompleteBlogNode,
    persist_node: PersistBlogNode,
) -> StateGraph:
    """Constructs LangGraph StateGraph following exact section editing architecture:
    START -> load -> generate_edit -> validate_section -> PASS -> replace_and_reassemble -> validate_complete -> PASS -> persist_blog -> END
                                                        -> FAIL -> END                                          -> FAIL -> END
    """
    builder = StateGraph(EditingState)

    builder.add_node("load", load_node)
    builder.add_node("generate_edit", generate_edit_node)
    builder.add_node("validate_section", validate_section_node)
    builder.add_node("replace_and_reassemble", replace_reassemble_node)
    builder.add_node("validate_complete", validate_complete_node)
    builder.add_node("persist_blog", persist_node)

    builder.add_edge(START, "load")
    builder.add_edge("load", "generate_edit")
    builder.add_edge("generate_edit", "validate_section")

    builder.add_conditional_edges(
        "validate_section",
        route_after_section_validation,
        {
            "replace_and_reassemble": "replace_and_reassemble",
            END: END
        }
    )

    builder.add_edge("replace_and_reassemble", "validate_complete")

    builder.add_conditional_edges(
        "validate_complete",
        route_after_complete_validation,
        {
            "persist_blog": "persist_blog",
            END: END
        }
    )

    builder.add_edge("persist_blog", END)

    return builder


def create_editing_graph(
    load_node: LoadBlogContextNode,
    generate_edit_node: GenerateEditNode,
    validate_section_node: ValidateSectionNode,
    replace_reassemble_node: ReplaceAndReassembleNode,
    validate_complete_node: ValidateCompleteBlogNode,
    persist_node: PersistBlogNode,
    checkpointer: Optional[Any] = None,
) -> CompiledStateGraph:
    """Convenience factory constructing and compiling section editing graph."""
    builder = build_editing_graph(
        load_node=load_node,
        generate_edit_node=generate_edit_node,
        validate_section_node=validate_section_node,
        replace_reassemble_node=replace_reassemble_node,
        validate_complete_node=validate_complete_node,
        persist_node=persist_node,
    )
    if checkpointer is not None:
        return builder.compile(checkpointer=checkpointer)
    return builder.compile()


# Aliases for backward compatibility
ReassembleAndValidateCompleteBlogNode = ReplaceAndReassembleNode
SaveEditedBlogNode = PersistBlogNode
