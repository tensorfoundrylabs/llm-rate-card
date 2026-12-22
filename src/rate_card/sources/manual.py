from collections.abc import Iterator
from pathlib import Path
from typing import Any, ClassVar, Literal

import yaml

from rate_card.types import PartialEntry


class Manual:
    """Hand-verified entries for models the other sources do not carry."""

    name = "manual"
    role: ClassVar[Literal["secondary"]] = "secondary"

    def __init__(self, path: str, enabled: bool = True, **_kwargs: Any) -> None:
        self.path = Path(path)
        self.enabled = enabled

    def fetch(self) -> list[dict[str, Any]]:
        with open(self.path) as fh:
            return yaml.safe_load(fh)  # type: ignore[no-any-return]

    def transform(self, raw: list[dict[str, Any]]) -> Iterator[PartialEntry]:
        for item in raw:
            entry: PartialEntry = {**item}  # type: ignore[typeddict-item]
            entry["key"] = f"{item['provider']}:{item['model_id']}"
            entry["sources"] = [self.name]
            yield entry
