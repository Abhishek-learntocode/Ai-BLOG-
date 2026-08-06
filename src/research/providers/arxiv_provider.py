import logging
from typing import List
import arxiv
from src.research.research_models import ResearchResult
from src.research.providers.base_provider import BaseResearchProvider

logger = logging.getLogger(__name__)


class ArxivProvider(BaseResearchProvider):
    """Arxiv research provider for academic paper abstracts."""

    @property
    def provider_name(self) -> str:
        return "Arxiv"

    def search(self, query: str, max_results: int = 2) -> List[ResearchResult]:
        results: List[ResearchResult] = []
        try:
            client = arxiv.Client()
            search_query = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            for paper in client.results(search_query):
                results.append(
                    ResearchResult(
                        title=paper.title,
                        url=paper.entry_id,
                        content=paper.summary.replace("\n", " "),
                        provider=self.provider_name,
                        relevance_score=0.85
                    )
                )
        except Exception as exc:
            logger.warning(f"Arxiv search failed for query '{query}': {exc}")

        return results
