"""The content of a data file, without how a file format stores it."""

from dataclasses import dataclass
from dataclasses import field
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

# The class of a group if the file gives it in a wrong way, such as a number
WRONG_CLASS = "not a base class"


@dataclass
class Item:
    """A group, a field, an attribute or a missing item, in one location.

    In each location, a group or field has the same ``content`` list.
    So more than one path can lead to a list, and a group can be below itself.
    """

    kind: str
    name: Optional[str]
    class_name: Optional[str] = None
    # Only a string is needed: another value can be None
    value: Any = None
    # The attributes, and the items that a group directly contains
    content: List["Item"] = field(default_factory=list)
    # The other root groups of the file, only for the root group
    other_roots: List["Item"] = field(default_factory=list)

    @property
    def step(self) -> str:
        """How a path shows this item."""
        name = "(no name)" if self.name is None else self.name or '""'
        return f"@{name}" if self.kind == "attribute" else name

    def find(self, kind: str, name: str) -> Optional["Item"]:
        for item in self.content:
            if (item.kind, item.name) == (kind, name):
                return item
        return None


def different_items(root: Item) -> Dict[str, Item]:
    """The groups and fields, each one only on the first path that leads to it."""
    found = {"": root}
    passed = {id(root.content)}
    paths = [""]
    for path in paths:
        for child in sorted(found[path].content, key=lambda item: item.step):
            if child.kind in ("group", "field") and id(child.content) not in passed:
                passed.add(id(child.content))
                paths.append(f"{path}/{child.step}")
                found[paths[-1]] = child
    return found
