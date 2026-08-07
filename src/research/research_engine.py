import logging
from typing import List, Optional
from src.state.blog_state import BlogState
from src.research.research_models import ResearchContext, ResearchResult
from src.research.providers.base_provider import BaseResearchProvider
from src.research.providers.duckduckgo_provider import DuckDuckGoProvider
from src.research.providers.wikipedia_provider import WikipediaProvider
from src.research.providers.arxiv_provider import ArxivProvider
from src.workflow.blog_service import emit_progress

logger = logging.getLogger(__name__)


class ResearchEngine:
    """V5 ResearchEngine accepts and enriches BlogState with ResearchContext."""

    def __init__(self, providers: Optional[List[BaseResearchProvider]] = None):
        self.providers: List[BaseResearchProvider] = providers or [
            DuckDuckGoProvider(),
            WikipediaProvider(),
            ArxivProvider()
        ]

    def research(self, state: BlogState) -> BlogState:
        """Executes research providers on state.query and populates state.research_context with live milestone reporting."""
        if not state or not state.query:
            raise ValueError("BlogState query cannot be empty.")

        clean_query = state.query.strip()
        aggregated_results: List[ResearchResult] = []

        emit_progress(f"Generating search queries for '{clean_query}' across DuckDuckGo, Wikipedia, & ArXiv...", node="Research")

        for idx, provider in enumerate(self.providers, 1):
            emit_progress(f"Searching provider {idx}/{len(self.providers)}: '{provider.provider_name}'...", node="Research")
            try:
                provider_results = provider.search(clean_query)
                aggregated_results.extend(provider_results)
            except Exception as exc:
                logger.error(f"Error executing research provider '{provider.provider_name}': {exc}")

        emit_progress(f"Collected {len(aggregated_results)} research sources. Building research context...", node="Research")

        state.research_context = ResearchContext(
            query=clean_query,
            results=aggregated_results
        )

        return state
