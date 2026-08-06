import logging
from typing import List
import wikipedia
from src.research.research_models import ResearchResult
from src.research.providers.base_provider import BaseResearchProvider

logger = logging.getLogger(__name__)


class WikipediaProvider(BaseResearchProvider):
    """Wikipedia research provider for encyclopedia summary lookup."""

    @property
    def provider_name(self) -> str:
        return "Wikipedia"

    def search(self, query: str, max_results: int = 2) -> List[ResearchResult]:
        results: List[ResearchResult] = []
        try:
            wikipedia.set_user_agent("AIBlogAgent/1.0 (https://github.com/example/aiblogagent)")
            wiki_titles = wikipedia.search(query, results=max_results)
            for title in wiki_titles:
                try:
                    summary = wikipedia.summary(title, sentences=4, auto_suggest=False)
                    page = wikipedia.page(title, auto_suggest=False)
                    results.append(
                        ResearchResult(
                            title=page.title,
                            url=page.url,
                            content=summary,
                            provider=self.provider_name,
                            relevance_score=0.95
                        )
                    )
                except Exception as inner_exc:
                    logger.debug(f"Failed to fetch Wikipedia summary for '{title}': {inner_exc}")
        except Exception as exc:
            logger.warning(f"Wikipedia search failed for query '{query}': {exc}")

        return results
