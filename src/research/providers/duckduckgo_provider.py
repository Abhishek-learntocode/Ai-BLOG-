import logging
from typing import List

try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

from src.research.research_models import ResearchResult
from src.research.providers.base_provider import BaseResearchProvider

logger = logging.getLogger(__name__)


class DuckDuckGoProvider(BaseResearchProvider):
    """DuckDuckGo research provider for general web search results."""

    @property
    def provider_name(self) -> str:
        return "DuckDuckGo"

    def search(self, query: str, max_results: int = 3) -> List[ResearchResult]:
        results: List[ResearchResult] = []
        try:
            with DDGS() as ddgs:
                ddg_results = list(ddgs.text(query, max_results=max_results))
                for item in ddg_results:
                    results.append(
                        ResearchResult(
                            title=item.get("title", "DuckDuckGo Result"),
                            url=item.get("href", ""),
                            content=item.get("body", ""),
                            provider=self.provider_name,
                            relevance_score=0.9
                        )
                    )
        except Exception as exc:
            logger.warning(f"DuckDuckGo search failed for query '{query}': {exc}")

        return results
