# Domain Models: V2 Scope

## Overview

The V2 domain models represent the intermediate data representations passed between components in the linear pipeline. They are located in [`src/blueprint.py`](file:///c:/Users/Abhishek/IIITH/IITH/PROJECTS/working/AI%20BLOG%20AGENT/src/blueprint.py).

---

## 1. `Section`

Represents a single planned section within a blog outline.

### Fields

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `heading` | `str` | Title/heading of the section. |
| `objective` | `str` | Core objective or goal explaining what this section covers. |
| `key_points` | `List[str]` | List of bullet points / sub-topics to address in the section content. |

---

## 2. `BlogBlueprint`

Represents the complete blog plan produced by `BlogPlanner` and consumed by `BlogWriter`.

### Fields

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `title` | `str` | Suggested title for the blog post. |
| `audience` | `str` | Description of the target reader audience. |
| `reading_time` | `str` | Estimated reading duration (e.g. `"10 min read"`). |
| `sections` | `List[Section]` | Dynamic list of `Section` objects. |

### Serialization Methods

- `to_dict() -> Dict[str, Any]`: Serializes model into a Python dictionary.
- `to_json(indent: int = 2) -> str`: Converts model into a formatted JSON string.
- `from_dict(data: Dict[str, Any]) -> BlogBlueprint`: Instantiates model from dictionary.
- `from_json(json_str: str) -> BlogBlueprint`: Deserializes JSON string into model.
