from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class NormalizedOrder:
    """Internal row for validation. Keep review hints out of the export payload."""

    values: dict[str, Any] = field(repr=False)
    review_fields: tuple[str, ...]
    originals: dict[str, Any] = field(repr=False)
