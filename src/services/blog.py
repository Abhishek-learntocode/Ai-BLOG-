import json
import uuid
import logging
from datetime import datetime, timezone
from typing import List, Optional, Any, Tuple, Dict

from src.models.domain import Blog, BlogSection, BlogPlan
from src.models.database import SessionLocal, BlogEntity, WorkspaceEntity
from src.services.workspace import WorkspaceNotFoundError

logger = logging.getLogger(__name__)


class BlogNotFoundError(Exception):
    """Raised when a blog is not found in database."""
    pass


class WorkspaceMismatchError(Exception):
    """Raised when a requested blog does not belong to the target workspace."""
    pass


class PlannerError(Exception):
    """Raised when BlogPlanner fails to generate a valid BlogPlan."""
    pass


class BlogService:
    """Service layer managing Blog persistence operations, workspace isolation, and section updates."""

    def create_blog(
        self,
        workspace_id: str,
        title: str = "Untitled Blog",
        content: str = "",
        sections: Optional[List[BlogSection]] = None,
        min_word_count: int = 0,
        max_word_count: int = 500,
        status: str = "generating"
    ) -> Blog:
        """Creates a new Blog in generating status under specified workspace. Generates unique blog_id."""
        session = SessionLocal()
        try:
            ws_entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not ws_entity:
                raise WorkspaceNotFoundError(f"Workspace with ID '{workspace_id}' not found.")

            sec_dicts = [
                {
                    "section_id": s.section_id,
                    "heading": s.heading,
                    "order": s.order,
                    "content": s.content
                }
                for s in (sections or [])
            ]

            b_entity = BlogEntity(
                id=str(uuid.uuid4()),
                workspace_id=workspace_id,
                title=title,
                content=content,
                sections_json=json.dumps(sec_dicts),
                min_word_count=min_word_count,
                max_word_count=max_word_count,
                status=status
            )
            session.add(b_entity)
            session.commit()
            session.refresh(b_entity)
            return Blog(
                blog_id=b_entity.id,
                workspace_id=b_entity.workspace_id,
                title=b_entity.title,
                content=b_entity.content or "",
                sections=sections or [],
                min_word_count=b_entity.min_word_count or 0,
                max_word_count=b_entity.max_word_count,
                status=b_entity.status,
                created_at=b_entity.created_at,
                updated_at=b_entity.updated_at
            )
        except Exception as exc:
            session.rollback()
            logger.error(f"Error creating blog for workspace '{workspace_id}': {exc}", exc_info=True)
            raise exc
        finally:
            session.close()

    def get_blog(self, workspace_id: str, blog_id: str) -> Blog:
        """Retrieves blog by workspace_id and blog_id, enforcing workspace isolation."""
        session = SessionLocal()
        try:
            b_entity = session.query(BlogEntity).filter(BlogEntity.id == blog_id).first()
            if not b_entity:
                raise BlogNotFoundError(f"Blog with ID '{blog_id}' not found.")

            if b_entity.workspace_id != workspace_id:
                ws_entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
                if not ws_entity:
                    raise WorkspaceNotFoundError(f"Workspace with ID '{workspace_id}' not found.")
                raise WorkspaceMismatchError(f"Blog '{blog_id}' does not belong to workspace '{workspace_id}'.")

            sec_dicts = b_entity.get_sections()
            sections = [
                BlogSection(
                    section_id=s.get("section_id", str(uuid.uuid4())),
                    heading=s.get("heading", ""),
                    order=s.get("order", 1),
                    content=s.get("content", "")
                )
                for s in sec_dicts
            ]

            return Blog(
                blog_id=b_entity.id,
                workspace_id=b_entity.workspace_id,
                title=b_entity.title,
                content=b_entity.content or "",
                sections=sections,
                min_word_count=b_entity.min_word_count or 0,
                max_word_count=b_entity.max_word_count,
                status=b_entity.status,
                created_at=b_entity.created_at,
                updated_at=b_entity.updated_at
            )
        finally:
            session.close()

    def delete_blog(self, workspace_id: str, blog_id: str) -> None:
        """Deletes a single blog by blog_id within workspace."""
        session = SessionLocal()
        try:
            ws_entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not ws_entity:
                raise WorkspaceNotFoundError(f"Workspace with ID '{workspace_id}' not found.")

            b_entity = session.query(BlogEntity).filter(BlogEntity.id == blog_id).first()
            if not b_entity:
                raise BlogNotFoundError(f"Blog with ID '{blog_id}' not found.")
            if b_entity.workspace_id != workspace_id:
                raise WorkspaceMismatchError(f"Blog '{blog_id}' does not belong to workspace '{workspace_id}'.")

            session.delete(b_entity)
            session.commit()
            logger.info(f"Deleted blog '{blog_id}' from workspace '{workspace_id}'.")
        except (BlogNotFoundError, WorkspaceNotFoundError, WorkspaceMismatchError):
            raise
        except Exception as exc:
            session.rollback()
            logger.error(f"Error deleting blog '{blog_id}': {exc}")
            raise exc
        finally:
            session.close()

    def list_blogs(self, workspace_id: str) -> List[Blog]:
        """Lists all blogs belonging to specified workspace."""
        session = SessionLocal()
        try:
            ws_entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not ws_entity:
                raise WorkspaceNotFoundError(f"Workspace with ID '{workspace_id}' not found.")

            b_entities = session.query(BlogEntity).filter(BlogEntity.workspace_id == workspace_id).all()
            result = []
            for b_entity in b_entities:
                sec_dicts = b_entity.get_sections()
                sections = [
                    BlogSection(
                        section_id=s.get("section_id", str(uuid.uuid4())),
                        heading=s.get("heading", ""),
                        order=s.get("order", 1),
                        content=s.get("content", "")
                    )
                    for s in sec_dicts
                ]
                result.append(
                    Blog(
                        blog_id=b_entity.id,
                        workspace_id=b_entity.workspace_id,
                        title=b_entity.title,
                        content=b_entity.content or "",
                        sections=sections,
                        min_word_count=b_entity.min_word_count or 0,
                        max_word_count=b_entity.max_word_count,
                        status=b_entity.status,
                        created_at=b_entity.created_at,
                        updated_at=b_entity.updated_at
                    )
                )
            return result
        finally:
            session.close()

    def update_blog(
        self,
        workspace_id: str,
        blog_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None,
        sections: Optional[List[BlogSection]] = None,
        status: Optional[str] = None
    ) -> Blog:
        """Updates existing Blog record in database with new content/sections. No versioning table created."""
        session = SessionLocal()
        try:
            ws_entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not ws_entity:
                raise WorkspaceNotFoundError(f"Workspace with ID '{workspace_id}' not found.")

            b_entity = session.query(BlogEntity).filter(BlogEntity.id == blog_id).first()
            if not b_entity:
                raise BlogNotFoundError(f"Blog with ID '{blog_id}' not found.")

            if b_entity.workspace_id != workspace_id:
                raise WorkspaceMismatchError(f"Blog '{blog_id}' does not belong to workspace '{workspace_id}'.")

            if title is not None:
                b_entity.title = title
            if content is not None:
                b_entity.content = content
            if status is not None:
                b_entity.status = status
            if sections is not None:
                sec_dicts = [
                    {
                        "section_id": s.section_id,
                        "heading": s.heading,
                        "order": s.order,
                        "content": s.content
                    }
                    for s in sections
                ]
                b_entity.sections_json = json.dumps(sec_dicts)

            b_entity.updated_at = datetime.now(timezone.utc)
            session.commit()
            session.refresh(b_entity)

            sec_dicts = b_entity.get_sections()
            updated_sections = [
                BlogSection(
                    section_id=s.get("section_id", str(uuid.uuid4())),
                    heading=s.get("heading", ""),
                    order=s.get("order", 1),
                    content=s.get("content", "")
                )
                for s in sec_dicts
            ]

            return Blog(
                blog_id=b_entity.id,
                workspace_id=b_entity.workspace_id,
                title=b_entity.title,
                content=b_entity.content or "",
                sections=updated_sections,
                min_word_count=b_entity.min_word_count or 0,
                max_word_count=b_entity.max_word_count,
                status=b_entity.status,
                created_at=b_entity.created_at,
                updated_at=b_entity.updated_at
            )
        except Exception as exc:
            session.rollback()
            logger.error(f"Error updating blog '{blog_id}': {exc}", exc_info=True)
            raise exc
        finally:
            session.close()

    def update_sections(
        self,
        workspace_id: str,
        blog_id: str,
        sections: List[BlogSection]
    ) -> Blog:
        """Updates sections of an existing Blog in place."""
        return self.update_blog(workspace_id=workspace_id, blog_id=blog_id, sections=sections)


class BlogValidator:
    """Deterministic validator enforcing min/max word limit constraints."""

    def validate(self, state_or_content: Any, max_word_count: Optional[int] = None, min_word_count: Optional[int] = None) -> Tuple[bool, List[str], Dict[str, Any]]:
        issues: List[str] = []

        if isinstance(state_or_content, str):
            content = state_or_content
            max_limit = max_word_count if max_word_count and max_word_count > 0 else 500
            min_limit = min_word_count if min_word_count and min_word_count > 0 else 0
        else:
            state = state_or_content
            content = getattr(state, "rendered_markdown", "") or getattr(state, "content", "") or ""
            plan = getattr(state, "blog_plan", None) or getattr(state, "blueprint", None)
            if plan and hasattr(plan, "max_word_count") and plan.max_word_count:
                max_limit = plan.max_word_count
            elif hasattr(state, "max_word_count") and getattr(state, "max_word_count", None):
                max_limit = getattr(state, "max_word_count")
            else:
                max_limit = 500
            # Extract min_word_count from plan or state
            if plan and hasattr(plan, "min_word_count") and plan.min_word_count:
                min_limit = plan.min_word_count
            elif hasattr(state, "min_word_count") and getattr(state, "min_word_count", None):
                min_limit = getattr(state, "min_word_count")
            else:
                min_limit = 0

        total_words = len(content.split()) if content else 0

        if not content or not content.strip():
            issues.append("Blog content is empty.")

        if total_words > max_limit:
            issues.append(f"Blog contains {total_words} words but maximum is {max_limit}.")

        if min_limit > 0 and total_words < min_limit:
            issues.append(f"Blog contains {total_words} words but minimum is {min_limit}.")

        passed = len(issues) == 0
        metrics = {
            "Total Words": total_words,
            "Min Limit": min_limit,
            "Max Limit": max_limit,
            "Validation Status": "PASSED" if passed else "FAILED",
            "Issues": issues
        }

        return passed, issues, metrics



class BlogPlanner:
    """Planner node wrapper generating BlogPlan via LLMService. Halts generation cleanly on LLM failure."""

    def __init__(self, llm: Any):
        self.llm = llm
        self.last_attempt_count = 0

    def _validate_plan(self, plan: Any, max_word_count: int) -> None:
        """Validates BlogPlan post-conditions:
        - sections exists and non-empty
        - title exists
        - every section has heading, objective, key_points, positive word budget
        - total section budget does not exceed max_word_count (normalize if necessary)
        """
        if not plan or not getattr(plan, "sections", None) or len(plan.sections) == 0:
            raise PlannerError("BlogPlan must contain at least one section.")
        if not getattr(plan, "title", None) or not plan.title.strip():
            raise PlannerError("BlogPlan title cannot be empty.")

        total_budget = 0
        for sec in plan.sections:
            if not getattr(sec, "heading", None) or not sec.heading.strip():
                raise PlannerError("BlogSection heading cannot be empty.")
            budget = getattr(sec, "estimated_word_count", 0) or 0
            if budget <= 0:
                sec.estimated_word_count = 100
                budget = 100
            total_budget += budget

        if total_budget > max_word_count:
            scale = max_word_count / total_budget
            for sec in plan.sections:
                sec.estimated_word_count = max(1, int(sec.estimated_word_count * scale))

    def plan(self, state: Any) -> BlogPlan:
        from src.prompts.generation import format_planner_inputs, planner_prompt
        from src.services.llm import LLMExecutionError

        user_query = getattr(state, "user_query", "") or getattr(state, "query", "")
        blog_details = getattr(state, "blog_details", None) or getattr(state, "request", None)
        research_context = getattr(state, "research_context", None)

        inputs = format_planner_inputs(user_query=user_query, blog_details=blog_details, research_context=research_context)
        max_word_count = inputs["max_word_count"]
        min_word_count = inputs["min_word_count"]

        self.last_attempt_count = 0
        last_exception = None
        for attempt in range(1, 3):
            self.last_attempt_count = attempt
            try:
                if hasattr(self.llm, "with_structured_output"):
                    structured_llm = self.llm.with_structured_output(BlogPlan)
                    try:
                        chain = planner_prompt | structured_llm
                        result = chain.invoke(inputs)
                        if not isinstance(result, (BlogPlan, dict)) and hasattr(structured_llm, "invoke"):
                            result = structured_llm.invoke(inputs)
                    except Exception:
                        if hasattr(structured_llm, "invoke"):
                            result = structured_llm.invoke(inputs)
                        else:
                            raise
                    if isinstance(result, BlogPlan):
                        result.max_word_count = max_word_count
                        result.min_word_count = min_word_count
                        self._validate_plan(result, max_word_count)
                        return result
                    elif isinstance(result, dict):
                        plan_obj = BlogPlan.model_validate(result)
                        plan_obj.max_word_count = max_word_count
                        plan_obj.min_word_count = min_word_count
                        self._validate_plan(plan_obj, max_word_count)
                        return plan_obj
                raise LLMExecutionError("LLM instance does not support structured output.")
            except Exception as exc:
                last_exception = exc
                logger.warning(f"BlogPlanner attempt {attempt} failed: {exc}")

        logger.error(f"BlogPlanner failed after 2 attempts: {last_exception}", exc_info=True)
        raise PlannerError(f"Planner failed to generate valid BlogPlan after retry: {last_exception}")


class BlogWriter:
    """Writer node wrapper generating sections via LLMService. Halts generation cleanly on LLM failure."""

    def __init__(self, llm: Any):
        self.llm = llm

    def write(self, state: Any) -> Any:
        from src.prompts.generation import section_writer_prompt, format_research_for_prompt
        from src.services.llm import LLMExecutionError

        plan = getattr(state, "blog_plan", None) or getattr(state, "blueprint", None)
        if not plan or not getattr(plan, "sections", None) or len(plan.sections) == 0:
            raise LLMExecutionError("Writer requires a valid BlogPlan with non-empty sections.")

        research_str = format_research_for_prompt(getattr(state, "research_context", None))
        total_sections = len(plan.sections)
        max_word_count = plan.max_word_count

        base_budget = max_word_count // total_sections
        remainder = max_word_count % total_sections

        generated_sections: List[BlogSection] = []
        for idx, sec in enumerate(plan.sections, 1):
            heading = getattr(sec, "heading", f"Section {idx}")
            sec_id = getattr(sec, "section_id", None) or f"sec-{idx}"
            sec_budget = base_budget + (1 if idx <= remainder else 0)

            try:
                target_llm = getattr(self.llm, "llm", self.llm)
                chain = section_writer_prompt | target_llm
                res = chain.invoke({
                    "blog_title": plan.title,
                    "audience": getattr(plan, "audience", "General"),
                    "tone": getattr(plan, "tone_style", "Professional"),
                    "language": "English",
                    "section_word_count": sec_budget,
                    "section_heading": heading,
                    "section_objective": getattr(sec, "objective", f"Cover {heading}"),
                    "key_points": getattr(sec, "key_points", []),
                    "research_summary": research_str
                })
                if hasattr(res, "content") and isinstance(res.content, str):
                    content = res.content.strip()
                elif hasattr(res, "content") and hasattr(res.content, "strip"):
                    content = str(res.content).strip()
                else:
                    content = str(res).strip()

                if not content or content.startswith("<MagicMock"):
                    raise LLMExecutionError(f"Writer returned invalid section content for '{heading}'.")

                words = content.split()
                if len(words) > sec_budget:
                    logger.warning(
                        "Writer output for section '%s' exceeded budget (%s > %s); trimming to hard cap.",
                        heading,
                        len(words),
                        sec_budget,
                    )
                    content = " ".join(words[:sec_budget]).strip()
            except Exception as exc:
                logger.error(f"Writer LLM execution failed for section '{heading}': {exc}", exc_info=True)
                raise exc

            new_sec = BlogSection(
                section_id=sec_id,
                heading=heading,
                order=idx,
                content=content,
                generated_content=content
            )
            generated_sections.append(new_sec)

        state.generated_sections = generated_sections
        return state


class MarkdownAssembler:
    """Deterministic markdown assembler combining generated sections."""

    def assemble(self, state: Any) -> Any:
        plan = getattr(state, "blog_plan", None) or getattr(state, "blueprint", None)
        sections = getattr(state, "generated_sections", []) or []

        title = plan.title if (plan and plan.title) else getattr(state, "user_query", "Untitled Blog")
        body_parts = [f"## {s.heading}\n\n{s.content}" for s in sections]
        rendered = f"# {title}\n\n" + "\n\n".join(body_parts)

        state.rendered_markdown = rendered
        return state


class SectionEditor:
    """Section Editor node wrapper executing LLMService for single section editing."""

    def __init__(self, llm: Any):
        self.llm = llm

    def edit_section(
        self,
        section_title: str,
        section_content: str,
        operation: str = "IMPROVE",
        instruction: Optional[str] = None,
        prev_content: Optional[str] = None,
        next_content: Optional[str] = None,
        tone: str = "Professional",
        audience: str = "Software Engineers",
        max_word_count: int = 500
    ) -> str:
        from src.prompts.editing import section_editor_prompt, format_editor_inputs
        from src.services.llm import LLMExecutionError

        inputs = format_editor_inputs(
            current_section_title=section_title,
            current_section_content=section_content,
            edit_operation=operation,
            custom_prompt=instruction,
            prev_section_content=prev_content,
            next_section_content=next_content,
            target_audience=audience,
            tone=tone,
            max_word_count=max_word_count
        )

        try:
            target_llm = getattr(self.llm, "llm", self.llm)
            chain = section_editor_prompt | target_llm
            res = chain.invoke(inputs)
            if hasattr(res, "content") and isinstance(res.content, str):
                edited = res.content.strip()
            elif hasattr(res, "content") and hasattr(res.content, "strip"):
                edited = str(res.content).strip()
            else:
                edited = str(res).strip()

            if not edited or edited.startswith("<MagicMock"):
                raise LLMExecutionError(f"Section editor returned empty edited content for '{section_title}'.")
            return edited
        except Exception as exc:
            logger.error(f"Section editor LLM invocation failed for '{section_title}': {exc}")
            raise exc
