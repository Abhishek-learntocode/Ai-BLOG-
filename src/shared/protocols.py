"""
Structural typing protocols defining core contracts for dependency inversion.
Uses Python typing.Protocol for clean, non-invasive interfaces without inheritance overhead.
"""

from typing import Protocol, Any, Dict, Optional, List, runtime_checkable


from src.shared.llm.protocol import LLMClientProtocol


@runtime_checkable
class LLMProviderProtocol(Protocol):
    """Interface for LLM completion / invocation abstractions."""

    def invoke(self, prompt: str, **kwargs: Any) -> str:
        ...


@runtime_checkable
class ResearchProviderProtocol(Protocol):
    """Interface for research data providers."""

    def search(self, query: str, **kwargs: Any) -> List[Dict[str, Any]]:
        ...


@runtime_checkable
class BaseRepositoryProtocol(Protocol):
    """Interface for persistence repositories."""

    def get_by_id(self, entity_id: str) -> Optional[Any]:
        ...

    def save(self, entity: Any) -> Any:
        ...


@runtime_checkable
class WorkspaceRepositoryProtocol(Protocol):
    """Interface for Workspace domain persistence repositories."""

    def create(self, workspace: Any) -> Any:
        ...

    def get(self, workspace_id: str) -> Optional[Any]:
        ...

    def list(self) -> List[Any]:
        ...

    def update(self, workspace: Any) -> Any:
        ...

    def delete(self, workspace_id: str) -> bool:
        ...

    def get_document_versions(self, workspace_id: str) -> List[Dict[str, Any]]:
        ...


@runtime_checkable
class ResearchEngineProtocol(Protocol):
    """Interface for research engine components."""

    def research(self, state: Any) -> Any:
        ...


@runtime_checkable
class BlogPlannerProtocol(Protocol):
    """Interface for blog planner components."""

    def plan(self, state: Any) -> Any:
        ...


@runtime_checkable
class BlogWriterProtocol(Protocol):
    """Interface for blog writer components."""

    def write(self, state: Any) -> Any:
        ...


@runtime_checkable
class MarkdownAssemblerProtocol(Protocol):
    """Interface for markdown assembly components."""

    def assemble(self, state: Any) -> str:
        ...


@runtime_checkable
class ContextBuilderProtocol(Protocol):
    """Interface for section editing context builder components."""

    def build_context(self, document: Any, section_id: str) -> Dict[str, Any]:
        ...


@runtime_checkable
class SectionEditorProtocol(Protocol):
    """Interface for section editor components."""

    def edit_section(self, context: Dict[str, Any], operation: Any, instruction: Optional[str] = None) -> str:
        ...


@runtime_checkable
class MarkdownRendererProtocol(Protocol):
    """Interface for document section markdown renderers."""

    def render(self, sections: List[Any], title: str = "") -> str:
        ...


@runtime_checkable
class BlogValidatorProtocol(Protocol):
    """Interface for blog quality & requirement validation components."""

    def validate(self, state: Any) -> Any:
        ...


@runtime_checkable
class BlogRepairerProtocol(Protocol):
    """Interface for targeted blog section repair components."""

    def repair(self, state: Any) -> Any:
        ...

