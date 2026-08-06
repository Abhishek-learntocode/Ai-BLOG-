from abc import ABC, abstractmethod
from typing import List
from src.research.research_models import ResearchResult


class BaseResearchProvider(ABC):
    """Abstract base class for all research providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Returns provider name."""
        pass

    @abstractmethod
    def search(self, query: str, max_results: int = 3) -> List[ResearchResult]:
        """Performs search and returns normalized list of ResearchResult objects."""
        pass
