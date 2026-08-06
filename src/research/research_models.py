import datetime
from typing import List
from pydantic import BaseModel, Field


class ResearchResult(BaseModel):
    """Represents a single research document retrieved from a provider."""
    title: str = Field(description="Title of the research source.")
    url: str = Field(description="URL or reference identifier of the source.")
    content: str = Field(description="Extracted summary or content snippet from the source.")
    provider: str = Field(description="Name of the research provider (e.g. DuckDuckGo, Wikipedia, Arxiv).")
    relevance_score: float = Field(default=1.0, description="Normalized relevance score.")


class ResearchContext(BaseModel):
    """Represents the complete research knowledge base collected before planning."""
    query: str = Field(description="Original search query.")
    generated_at: str = Field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(),
        description="Timestamp when research context was created."
    )
    results: List[ResearchResult] = Field(default_factory=list, description="Aggregated list of research results.")

    def format_summary(self) -> str:
        """Helper to format research findings for LLM prompt context."""
        if not self.results:
            return "No external research available."

        formatted_items = []
        for idx, item in enumerate(self.results, 1):
            formatted_items.append(
                f"[{idx}] Source: {item.title} ({item.provider})\n"
                f"    URL: {item.url}\n"
                f"    Content: {item.content[:500]}..."
            )
        return "\n\n".join(formatted_items)
