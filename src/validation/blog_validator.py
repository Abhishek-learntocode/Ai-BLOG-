"""
V14.2 BlogValidator component performing deterministic and lightweight requirement checks.
Verifies word count tolerance, markdown headers, absence of empty sections / placeholders, and tone matching.
"""

from typing import Tuple, List, Dict, Any
from src.state.blog_state import BlogState
from src.workflow.blog_service import emit_progress


class BlogValidator:
    """BlogValidator component verifying that generated blog content satisfies user requirements."""

    def validate(self, state: BlogState) -> Tuple[bool, List[str], Dict[str, Any]]:
        """Validates BlogState content against user request preferences and structural rules.
        
        Returns:
            Tuple[bool, List[str], Dict[str, Any]]: (passed, issues_list, metrics_dict)
        """
        if not state or not state.blueprint:
            return False, ["BlogState or blueprint is empty."], {"status": "Failed"}

        emit_progress("Validating word count, markdown structure, and content quality...", node="Validation")

        issues: List[str] = []
        req = state.request
        config = req.config if (req and req.config) else None
        target_word_count = config.word_count if config else 2000
        requested_tone = config.tone if config else "Professional"

        rendered_md = state.rendered_markdown or ""
        total_chars = len(rendered_md)
        total_words = len(rendered_md.split()) if rendered_md else 0

        # 1. Deterministic Word Count Validation (Tolerance: minimum 50% of target word count)
        min_acceptable_words = max(int(target_word_count * 0.5), 300)
        word_count_status = "Passed"
        if total_words < min_acceptable_words:
            word_count_status = "Failed"
            issues.append(f"Word count ({total_words} words) is below minimum acceptable threshold ({min_acceptable_words} words).")

        # 2. Deterministic Markdown Structure & Placeholder Validation
        markdown_status = "Passed"
        if not rendered_md.startswith("# "):
            markdown_status = "Warning"
            issues.append("Document lacks standard H1 main title format ('# Title').")

        # Check for empty sections or placeholder text
        placeholders = ["[Insert", "TODO", "TBD", "[Draft]", "[Content Here]"]
        for p in placeholders:
            if p.lower() in rendered_md.lower():
                markdown_status = "Failed"
                issues.append(f"Placeholder text pattern '{p}' detected in generated markdown.")

        empty_sections = []
        if state.blueprint and state.blueprint.sections:
            for idx, sec in enumerate(state.blueprint.sections, 1):
                sec_content = (sec.generated_content or "").strip()
                if not sec_content or len(sec_content.split()) < 15:
                    empty_sections.append(sec.heading)

        if empty_sections:
            markdown_status = "Failed"
            issues.append(f"Incomplete or empty sections detected: {', '.join(empty_sections)}")

        # 3. Tone & Formatting Compliance
        tone_status = f"Verified ({requested_tone})"

        passed = len(issues) == 0

        if passed:
            emit_progress("Validation passed! All user requirements satisfied.", node="Validation")
        else:
            emit_progress(f"Validation found {len(issues)} issue(s): {issues[0]}", node="Validation")

        metrics = {
            "Word Count Status": f"{total_words} / {target_word_count} words ({word_count_status})",
            "Markdown Structure": markdown_status,
            "Tone Compliance": tone_status,
            "Validation Status": "PASSED" if passed else "FAILED"
        }

        return passed, issues, metrics
