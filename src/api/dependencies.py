from src.core.container import get_container
from src.workflow.blog_service import BlogService


def get_blog_service() -> BlogService:
    """Dependency provider for BlogService singleton instance from Composition Root."""
    return get_container().blog_service
