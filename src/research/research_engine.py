import logging
from typing import List, Optional
from src.state.blog_state import BlogState
from src.research.research_models import ResearchContext, ResearchResult
from src.research.providers.base_provider import BaseResearchProvider
from src.research.providers.duckduckgo_provider import DuckDuckGoProvider
from src.research.providers.wikipedia_provider import WikipediaProvider
from src.research.providers.arxiv_provider import ArxivProvider
from src.observability.collector import TraceCollector

logger = logging.getLogger(__name__)


class ResearchEngine:
    """V9 ResearchEngine instrumented with hierarchical Trace Operations."""

    def __init__(self, providers: Optional[List[BaseResearchProvider]] = None):
        self.providers: List[BaseResearchProvider] = providers or [
            DuckDuckGoProvider(),
            WikipediaProvider(),
            ArxivProvider()
        ]

    def research(self, state: BlogState, collector: Optional[TraceCollector] = None) -> BlogState:
        """Executes research providers on state.query, tracing operations hierarchically."""
        if not state or not state.query:
            raise ValueError("BlogState query cannot be empty.")

        clean_query = state.query.strip()
        aggregated_results: List[ResearchResult] = []

        if collector:
            with collector.operation("Research Engine", stage="Research", metadata={"query": clean_query}) as root_op:
                for provider in self.providers:
                    op_name = f"{provider.provider_name} Search"
                    with collector.operation(op_name, stage="Research", component=provider.provider_name, parent_id=root_op.id) as prov_op:
                        try:
                            provider_results = provider.search(clean_query)
                            aggregated_results.extend(provider_results)
                            prov_op.metadata.update({
                                "provider": provider.provider_name,
                                "documents": len(provider_results),
                                "status": "success"
                            })
                        except Exception as exc:
                            logger.error(f"Error in research provider '{provider.provider_name}': {exc}")
                            prov_op.metadata.update({
                                "provider": provider.provider_name,
                                "documents": 0,
                                "error": str(exc),
                                "status": "failed"
                            })
        else:
            for provider in self.providers:
                try:
                    aggregated_results.extend(provider.search(clean_query))
                except Exception as exc:
                    logger.error(f"Error in research provider '{provider.provider_name}': {exc}")

        state.research_context = ResearchContext(
            query=clean_query,
            results=aggregated_results
        )
        return state
