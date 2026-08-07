"""
Core exception hierarchy for AI Blog Agent shared across domains.
"""


class BlogAgentException(Exception):
    """Base exception for all AI Blog Agent domain and application errors."""

    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class DomainException(BlogAgentException):
    """Exception raised when a domain rule or invariant is violated."""

    pass


class NotFoundException(DomainException):
    """Exception raised when a requested domain resource or entity is not found."""

    pass


class ValidationError(DomainException):
    """Exception raised when input data validation fails."""

    pass


class ServiceUnavailableError(BlogAgentException):
    """Exception raised when an external provider or service is unavailable."""

    pass
