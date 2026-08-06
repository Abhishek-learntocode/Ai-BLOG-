import json
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any


@dataclass
class Section:
    """Represents a single section in the blog blueprint."""
    heading: str
    objective: str
    key_points: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Section":
        return cls(
            heading=data.get("heading", ""),
            objective=data.get("objective", ""),
            key_points=data.get("key_points", [])
        )


@dataclass
class BlogBlueprint:
    """Represents the complete blog plan created by the Planner."""
    title: str
    audience: str
    reading_time: str
    sections: List[Section] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BlogBlueprint":
        raw_sections = data.get("sections", [])
        sections = [
            Section.from_dict(s) if isinstance(s, dict) else s
            for s in raw_sections
        ]
        return cls(
            title=data.get("title", ""),
            audience=data.get("audience", ""),
            reading_time=data.get("reading_time", ""),
            sections=sections
        )

    @classmethod
    def from_json(cls, json_str: str) -> "BlogBlueprint":
        data = json.loads(json_str)
        return cls.from_dict(data)
