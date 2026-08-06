import logging
from typing import List, Optional
from src.research.research_models import ResearchContext, ResearchResult
from src.research.providers.base_provider import BaseResearchProvider
from src.research.providers.duckduckgo_provider import DuckDuckGoProvider
from src.research.providers.wikipedia_provider import WikipediaProvider
from src.research.providers.arxiv_provider import ArxivProvider

logger = logging.getLogger(__name__)


class ResearchEngine:
    """ResearchEngine orchestrates research collection across all research providers."""

    def __init__(self, providers: Optional[List[BaseResearchProvider]] = None):
        self.providers: List[BaseResearchProvider] = providers or [
            DuckDuckGoProvider(),
            WikipediaProvider(),
            ArxivProvider()
        ]

    def research(self, query: str) -> ResearchContext:
        """Executes search across all registered providers and merges results into ResearchContext."""
        if not query or not query.strip():
            raise ValueError("Query for ResearchEngine cannot be empty.")

        clean_query = query.strip()
        aggregated_results: List[ResearchResult] = []

        for provider in self.providers:
            try:
                provider_results = provider.search(clean_query)
                aggregated_results.extend(provider_results)
            except Exception as exc:
                logger.error(f"Error executing research provider '{provider.provider_name}': {exc}")

        return ResearchContext(
            query=clean_query,
            results=aggregated_results
        )
