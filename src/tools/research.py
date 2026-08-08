import logging
from abc import ABC, abstractmethod
from typing import List
from src.models.domain import ResearchResult

logger = logging.getLogger(__name__)


class BaseResearchProvider(ABC):
    """Abstract base class for external research tools/providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Unique identifier string for provider."""
        pass

    @abstractmethod
    def search(self, query: str, max_results: int = 5) -> List[ResearchResult]:
        """Performs search execution against provider API."""
        pass


class DuckDuckGoProvider(BaseResearchProvider):
    """External research provider querying DuckDuckGo Search API."""

    @property
    def provider_name(self) -> str:
        return "DuckDuckGo"

    def search(self, query: str, max_results: int = 5) -> List[ResearchResult]:
        results: List[ResearchResult] = []
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                ddg_results = list(ddgs.text(query, max_results=max_results))
                for item in ddg_results:
                    title = item.get("title", "DuckDuckGo Result")
                    href = item.get("href", "")
                    body = item.get("body", "")
                    if title and body:
                        results.append(
                            ResearchResult(
                                title=title,
                                url=href,
                                content=body,
                                provider=self.provider_name
                            )
                        )
        except Exception as exc:
            logger.warning(f"DuckDuckGo search error for query '{query}': {exc}")
        return results


class WikipediaProvider(BaseResearchProvider):
    """External research provider querying Wikipedia API."""

    @property
    def provider_name(self) -> str:
        return "Wikipedia"

    def search(self, query: str, max_results: int = 3) -> List[ResearchResult]:
        results: List[ResearchResult] = []
        try:
            import wikipedia
            wikipedia.set_lang("en")
            search_titles = wikipedia.search(query, results=max_results)
            for title in search_titles:
                try:
                    summary = wikipedia.summary(title, sentences=3, auto_suggest=False)
                    page = wikipedia.page(title, auto_suggest=False)
                    results.append(
                        ResearchResult(
                            title=title,
                            url=page.url,
                            content=summary,
                            provider=self.provider_name
                        )
                    )
                except Exception as page_exc:
                    logger.debug(f"Wikipedia page fetch failed for '{title}': {page_exc}")
        except Exception as exc:
            logger.warning(f"Wikipedia search error for query '{query}': {exc}")
        return results


class ArxivProvider(BaseResearchProvider):
    """External research provider querying ArXiv scientific paper API."""

    @property
    def provider_name(self) -> str:
        return "ArXiv"

    def search(self, query: str, max_results: int = 3) -> List[ResearchResult]:
        results: List[ResearchResult] = []
        try:
            import arxiv
            client = arxiv.Client()
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            for result in client.results(search):
                results.append(
                    ResearchResult(
                        title=result.title,
                        url=result.entry_id,
                        content=result.summary.replace("\n", " "),
                        provider=self.provider_name
                    )
                )
        except Exception as exc:
            logger.warning(f"ArXiv search error for query '{query}': {exc}")
        return results
