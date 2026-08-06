from src.orchestration.blog_service import BlogService

_blog_service_instance = None


def get_blog_service() -> BlogService:
    """Dependency provider for BlogService singleton instance."""
    global _blog_service_instance
    if _blog_service_instance is None:
        _blog_service_instance = BlogService()
    return _blog_service_instance
