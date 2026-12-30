"""Read the content of an example in the NeXus Specification."""

import json
import re
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple

from .content import Item
from .statements.storage_hdf5 import class_from_value


def read_example(lines: List[str]) -> Tuple[Item, Dict[int, str]]:
    """The root group, and the path of the item on each line.

    The syntax is in the guide, "How to read the example of a statement".
    """
    root = Item("group", None, class_name="NXroot")
    paths: Dict[int, str] = {}
    locations: List[Tuple[Item, str]] = []
    # The indentation, the path and the item of the present line and its parents
    parents = [(-1, "", root)]
    for number, line in enumerate(lines):
        text = line.strip()
        if not text:
            continue
        if text.startswith("/:"):
            top = root
            if "/" in paths.values() or root.content:
                top = Item("group", None)
                root.other_roots.append(top)
            top.class_name, paths[number] = text[2:], "/"
            parents = [(-1, "", top)]
            continue

        indent = len(line) - len(line.lstrip())
        while parents[-1][0] >= indent:
            parents.pop()
        _, parent_path, parent = parents[-1]

        if text.startswith("@"):
            name, value = text[1:].split(" = ", 1)
            if name == "NX_class" and parent.kind == "group":
                parent.class_name = class_from_value(json.loads(value))
                continue
            item = Item("attribute", _read_name(name), value=json.loads(value))
        elif " -> " in text:
            name, path = text.split(" -> ")
            item = Item("missing", _read_name(name))
            locations.append((item, path))
        elif " = " in text or text.startswith("= "):
            name, value = re.split(" ?= ", text, maxsplit=1)
            item = Item("field", _read_name(name), value=json.loads(value))
        else:
            name, _, class_name = text.partition(":")
            item = Item("group", _read_name(name), class_name or None)

        paths[number] = f"{parent_path}/{item.step}"
        # A line below a second location or an attribute ``default`` is not another item
        if parent.kind in ("group", "field") or (
            parent.kind == "attribute" and parent.name != "default"
        ):
            parent.content.append(item)
        parents.append((indent, paths[number], item))
    _fill_locations(root, locations)
    return root, paths


def _fill_locations(root: Item, locations: List[Tuple[Item, str]]) -> None:
    """Without an item at the path, it stays a missing item."""
    # The path can lead to a location that comes later
    for _ in locations:
        for item, path in locations:
            found = _find(root, path)
            if item.kind == "missing" and found is not None:
                item.kind, item.class_name = found.kind, found.class_name
                item.value, item.content = found.value, found.content


def _find(root: Item, path: str) -> Optional[Item]:
    item: Optional[Item] = root
    for name in filter(None, path.split("/")):
        found = [item.find(kind, name) for kind in ("group", "field", "missing")]
        item = next((child for child in found if child is not None), None)
        if item is None:
            return None
    return item


def _read_name(text: str) -> Optional[str]:
    if not text:
        return None
    return "" if text == '""' else text
