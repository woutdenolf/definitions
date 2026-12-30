"""An item on one path."""

from dataclasses import dataclass
from typing import Optional
from typing import Tuple

from .classes import NexusItem
from .content import Item

Path = Tuple[str, ...]


@dataclass(frozen=True)
class ItemOnPath:
    item: Item
    path: Path
    # None for the root group
    parent: Optional["ItemOnPath"]
    coverage: str
    # The candidates that match the item
    matching: Tuple[NexusItem, ...] = ()
    # The NeXus groups that a group corresponds to
    corresponding: Tuple[NexusItem, ...] = ()
    # The number of root groups in the file, only for a root group
    root_count: int = 1

    @property
    def is_root(self) -> bool:
        return self.parent is None
