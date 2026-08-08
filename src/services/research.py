import hashlib
import json
import logging
import re
import uuid
from typing import List, Optional, Any, Dict

from src.models.domain import ResearchContext, ResearchResult
from src.models.database import SessionLocal, ResearchCacheEntity
from src.tools.research import BaseResearchProvider, DuckDuckGoProvider, WikipediaProvider, ArxivProvider

logger = logging.getLogger(__name__)


def normalize_query(query: str) -> str:
    """Deterministically normalizes a query topic: strips leading/trailing whitespace,
    collapses multiple spaces, and converts to lowercase.
    """
    if not query:
        return ""
    cleaned = re.sub(r"\s+", " ", query.strip().lower())
    return cleaned


def get_constraint_fingerprint(blog_details: Optional[Any]) -> str:
    """Generates a deterministic MD5 hash fingerprint from research-relevant blog_details fields."""
    if not blog_details:
        return "default_no_constraints"

    relevant_parts = []

    if isinstance(blog_details, dict):
        topic = blog_details.get("topic") or blog_details.get("title") or ""
        audience = blog_details.get("target_audience") or blog_details.get("audience") or ""
        tone = blog_details.get("tone") or ""
        keywords = blog_details.get("keywords") or blog_details.get("seo_keywords") or []
        constraints = blog_details.get("constraints") or []
    else:
        topic = getattr(blog_details, "topic", None) or getattr(blog_details, "title", None) or ""
        audience = getattr(blog_details, "target_audience", None) or getattr(blog_details, "audience", None) or ""
        tone = getattr(blog_details, "tone", None) or ""
        keywords = getattr(blog_details, "keywords", None) or getattr(blog_details, "seo_keywords", None) or []
        constraints = getattr(blog_details, "constraints", None) or []

    if topic:
        relevant_parts.append(f"topic:{normalize_query(str(topic))}")
    if audience:
        relevant_parts.append(f"audience:{str(audience).strip().lower()}")
    if tone:
        relevant_parts.append(f"tone:{str(tone).strip().lower()}")
    if keywords:
        sorted_kw = sorted([str(k).strip().lower() for k in keywords if str(k).strip()])
        relevant_parts.append(f"keywords:{','.join(sorted_kw)}")
    if constraints:
        sorted_const = sorted([str(c).strip().lower() for c in constraints if str(c).strip()])
        relevant_parts.append(f"constraints:{','.join(sorted_const)}")

    if not relevant_parts:
        return "default_no_constraints"

    fingerprint_raw = "|".join(relevant_parts)
    return hashlib.md5(fingerprint_raw.encode("utf-8")).hexdigest()


class ResearchService:
    """Service layer managing workspace-scoped research caching and external research tool execution."""

    def __init__(
        self,
        providers: Optional[List[BaseResearchProvider]] = None,
        repository: Optional[Any] = None
    ):
        self.providers = providers or [
            DuckDuckGoProvider(),
            WikipediaProvider(),
            ArxivProvider()
        ]
        self.repository = repository

    def research(
        self,
        workspace_id: str,
        user_query: str,
        blog_details: Optional[Any] = None,
        max_results_per_provider: int = 3
    ) -> ResearchContext:
        """Executes research flow:
        1. Normalize query
        2. Compute constraint fingerprint
        3. Check workspace-scoped DB cache
        4. If cache hit -> return stored ResearchContext (no external tools called)
        5. If cache miss -> call external research tools
        6. Normalize results to ResearchResult domain objects
        7. Persist cache for workspace_id + normalized_query
        8. Return ResearchContext (never fails generation on tool error)
        """
        norm_query = normalize_query(user_query)

        # 1. Check workspace-scoped research cache in database (workspace_id + normalized_query)
        if workspace_id:
            cached_context = self._get_from_cache(workspace_id, norm_query)
            if cached_context:
                logger.info(f"Research cache HIT for workspace '{workspace_id}' on query '{norm_query}'")
                return cached_context

        # 2. Cache MISS -> Call external research providers
        logger.info(f"Research cache MISS for workspace '{workspace_id}'. Invoking research providers...")
        collected_results: List[ResearchResult] = []
        warnings: List[str] = []

        for provider in self.providers:
            try:
                raw_results = provider.search(user_query, max_results=max_results_per_provider)
                if raw_results:
                    for res in raw_results:
                        if isinstance(res, ResearchResult):
                            collected_results.append(res)
                        elif isinstance(res, dict):
                            collected_results.append(
                                ResearchResult(
                                    title=res.get("title", "Untitled"),
                                    url=res.get("url", ""),
                                    content=res.get("content", ""),
                                    provider=res.get("provider", provider.provider_name)
                                )
                            )
            except Exception as prov_err:
                warning_msg = f"Research provider '{provider.provider_name}' failed: {prov_err}"
                logger.warning(warning_msg)
                warnings.append(warning_msg)

        context = ResearchContext(query=user_query, results=collected_results, warnings=warnings)

        # 3. Persist to workspace-scoped research cache in database
        if workspace_id:
            self._save_to_cache(workspace_id, norm_query, collected_results)

        return context

    def gather_research(
        self,
        query: str,
        workspace_id: Optional[str] = None,
        max_results_per_provider: int = 3
    ) -> ResearchContext:
        """Alias for research() for backward compatibility."""
        ws_id = workspace_id or "default_workspace"
        return self.research(workspace_id=ws_id, user_query=query, max_results_per_provider=max_results_per_provider)

    def _get_from_cache(self, workspace_id: str, normalized_query: str) -> Optional[ResearchContext]:
        """Reads workspace-scoped research cache from DB based on workspace_id and normalized_query."""
        session = SessionLocal()
        try:
            entity = session.query(ResearchCacheEntity).filter(
                ResearchCacheEntity.workspace_id == workspace_id,
                ResearchCacheEntity.normalized_query == normalized_query
            ).first()

            if entity and entity.research_json:
                cache_dict = json.loads(entity.research_json)
                if "results" in cache_dict:
                    results = [ResearchResult.model_validate(r) for r in cache_dict["results"]]
                    return ResearchContext(query=cache_dict.get("query", normalized_query), results=results)
            return None
        except Exception as cache_err:
            logger.warning(f"Cache read error for workspace '{workspace_id}': {cache_err}")
            return None
        finally:
            session.close()

    def _save_to_cache(self, workspace_id: str, normalized_query: str, results: List[ResearchResult]) -> None:
        """Writes workspace-scoped research cache to DB."""
        session = SessionLocal()
        try:
            cache_payload = {
                "query": normalized_query,
                "results": [r.model_dump() for r in results]
            }

            existing = session.query(ResearchCacheEntity).filter(
                ResearchCacheEntity.workspace_id == workspace_id,
                ResearchCacheEntity.normalized_query == normalized_query
            ).first()

            if existing:
                existing.research_json = json.dumps(cache_payload)
            else:
                cache_entity = ResearchCacheEntity(
                    id=str(uuid.uuid4()),
                    workspace_id=workspace_id,
                    normalized_query=normalized_query,
                    research_json=json.dumps(cache_payload)
                )
                session.add(cache_entity)

            session.commit()
            logger.info(f"Saved research cache for workspace '{workspace_id}' (query='{normalized_query}')")
        except Exception as save_err:
            session.rollback()
            logger.warning(f"Failed to save research cache for workspace '{workspace_id}': {save_err}")
        finally:
            session.close()


# Alias for backward compatibility
ResearchEngine = ResearchService
