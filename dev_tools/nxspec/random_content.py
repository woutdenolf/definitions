"""Random content of a data file, to test programs that read NeXus files.

The groups, fields and attributes are those that the NeXus classes describe, with values
of the right type. Then some changes are made, most of which are faults.
"""

import re
from dataclasses import replace
from datetime import datetime
from datetime import timezone
from typing import Any
from typing import Callable
from typing import Dict
from typing import List

from hypothesis import HealthCheck
from hypothesis import Phase
from hypothesis import given
from hypothesis import settings
from hypothesis import strategies as st

from .classes import NXDL
from .classes import NexusItem
from .content import WRONG_CLASS
from .content import Item
from .content import different_items
from .statements.model import class_items
from .statements.model import is_base_class

_MAX_DEPTH = 3
_WORDS = st.sampled_from(["energy", "temperature", "position", "counts", "angle"])
_TEXTS = st.sampled_from(["Water", "Silicon powder", "Test measurement", "Beamline 1"])
_INTEGERS = st.integers(1, 1000)
_FLOATS = st.floats(0.001, 1000).map(lambda value: round(value, 3))
_BOOLEANS = st.booleans()
_TIMES = st.datetimes(
    datetime(2000, 1, 1), datetime(2030, 1, 1), timezones=st.just(timezone.utc)
).map(lambda time: time.isoformat(timespec="seconds"))
_VALUES: Dict[str, st.SearchStrategy] = {
    "NX_INT": _INTEGERS,
    "NX_UINT": _INTEGERS,
    "NX_POSINT": _INTEGERS,
    "NX_FLOAT": _FLOATS,
    "NX_NUMBER": _FLOATS,
    "NX_COMPLEX": _FLOATS,
    "NX_BOOLEAN": _BOOLEANS,
    "NX_DATE_TIME": _TIMES,
}
_APPLICATIONS = st.sampled_from(["NXmx", "NXtomo", "NXsas", "NXxas", "NXarpes"])


@st.composite
def contents(draw: st.DrawFn) -> Item:
    """The root group of a file. More than one path can lead to an item."""
    names = draw(st.sampled_from([["entry"], ["entry1", "entry2"]]))
    root = Item("group", None, "NXroot")
    root.content.append(Item("attribute", "default", value=names[0]))
    root.content += [draw(_groups(name, "NXentry")) for name in names]
    for change in draw(st.lists(st.sampled_from(_CHANGES), max_size=3)):
        change(draw, root)
    return root


@st.composite
def _groups(draw: st.DrawFn, name: str, class_name: str, depth: int = 1) -> Item:
    group = Item("group", name, class_name)
    if class_name == "NXdata":
        _add_plot(draw, group)
        return group
    if class_name == "NXentry":
        _add(group, Item("attribute", "default", value="data"))
        _add(group, draw(_groups("data", "NXdata")))

    nexus_items = [item for item in class_items(class_name) if _is_usable(item, depth)]
    if not nexus_items:
        return group
    for nexus_item in draw(st.lists(st.sampled_from(nexus_items), max_size=5)):
        item_name = draw(_names(nexus_item))
        if nexus_item.kind == "group":
            _add(group, draw(_groups(item_name, nexus_item.type, depth + 1)))
        else:
            _add(
                group, Item(nexus_item.kind, item_name, value=draw(_values(nexus_item)))
            )
    return group


def _add_plot(draw: st.DrawFn, group: Item) -> None:
    """``x`` and ``counts`` of an NXdata, with the attributes to plot them."""
    size = draw(st.integers(2, 10))
    group.content += [
        Item("attribute", "signal", value="counts"),
        Item("attribute", "axes", value=["x"]),
        Item("field", "x", value=[round(0.1 * i, 1) for i in range(size)]),
        Item(
            "field",
            "counts",
            value=draw(st.lists(st.integers(0, 10000), min_size=size, max_size=size)),
        ),
    ]


def _is_usable(item: NexusItem, depth: int) -> bool:
    if item.elements[0].get("deprecated") or item.name in ("default", "target"):
        return False
    return item.kind != "group" or (depth < _MAX_DEPTH and is_base_class(item.type))


def _names(item: NexusItem) -> st.SearchStrategy[str]:
    """A name that the NeXus item allows, such as ``energy_errors`` for DATA_errors."""
    if item.name_type == "specified":
        return st.just(item.name)
    if item.kind == "group" and item.name_type == "any":
        return st.just(item.type[len("NX") :].lower())
    return _WORDS.map(lambda word: re.sub("[A-Z]+", word, item.name))


def _values(item: NexusItem) -> st.SearchStrategy[Any]:
    if item.name == "definition":
        return _APPLICATIONS
    enumeration = [
        value.get("value")
        for element in item.elements
        for value in element.iterfind(f"{NXDL}enumeration/{NXDL}item")
    ]
    if enumeration:
        return st.sampled_from(enumeration)
    return _VALUES.get(item.elements[0].get("type"), _TEXTS)


def _add(parent: Item, item: Item) -> None:
    """Do nothing if the parent already has an item with this name."""
    if item.step not in [other.step for other in parent.content]:
        parent.content.append(item)


def _draw_group(draw: st.DrawFn, root: Item) -> Item:
    items = different_items(root).values()
    groups = [item for item in items if item.kind == "group" and item is not root]
    return draw(st.sampled_from(groups))


def _change_class(draw: st.DrawFn, root: Item) -> None:
    """Can break check.group.base-class, content.group.class-presence"""
    classes = ["NXdat", "NXsampel", "NXmx", "detector", WRONG_CLASS, None]
    class_name = draw(st.sampled_from(classes))
    content = _draw_group(draw, root).content
    for parent in different_items(root).values():
        for item in parent.content:
            # The other locations of the group
            if item.content is content:
                item.class_name = class_name


def _add_group_in_wrong_place(draw: st.DrawFn, root: Item) -> None:
    """Can break check.group.described"""
    class_name = draw(st.sampled_from(["NXentry", "NXsample", "NXsource", "NXuser"]))
    group = draw(_groups(class_name[len("NX") :].lower(), class_name, _MAX_DEPTH))
    _add(_draw_group(draw, root), group)


def _add_item_with_wrong_name(draw: st.DrawFn, root: Item) -> None:
    """Can break content.item.name-pattern, content.item.name-length"""
    name = draw(st.sampled_from(["my-scan", "beam size", "température", "x" * 64]))
    group = _draw_group(draw, root)
    is_field = draw(st.booleans())
    item = Item("field", name, value=1.5) if is_field else draw(_groups(name, "NXdata"))
    _add(group, item)


def _add_undescribed(draw: st.DrawFn, root: Item) -> None:
    """Can break check.field.described, check.attribute.described"""
    kind = draw(st.sampled_from(["field", "attribute"]))
    _add(_draw_group(draw, root), Item(kind, "my_note", value=draw(_TEXTS)))


def _add_collection(draw: st.DrawFn, root: Item) -> None:
    collection = Item("group", "my_files", "NXcollection")
    collection.content += [draw(_groups("raw", "NXsample")), Item("group", "notes")]
    _add(_draw_group(draw, root), collection)


def _add_location(draw: st.DrawFn, root: Item) -> None:
    group = _draw_group(draw, root)
    _add(_draw_group(draw, root), replace(group, name=f"other_{group.name}"))


def _add_missing_item(draw: st.DrawFn, root: Item) -> None:
    """Can break content.item.existence"""
    _add(_draw_group(draw, root), Item("missing", "missing_data"))


def _change_default(draw: st.DrawFn, root: Item) -> None:
    """Can break convention.default.last-group"""
    values = ["my_files", "sample", "data1", ["data"]]
    default = Item("attribute", "default", value=draw(st.sampled_from(values)))
    group = _draw_group(draw, root)
    group.content[:] = [item for item in group.content if item.step != default.step]
    _add(group, default)


_CHANGES: List[Callable[[st.DrawFn, Item], None]] = [
    _change_class,
    _add_group_in_wrong_place,
    _add_item_with_wrong_name,
    _add_undescribed,
    _add_collection,
    _add_location,
    _add_missing_item,
    _change_default,
]


def random_content() -> Item:
    """The root group of a file. Each call gives other content."""
    roots: List[Item] = []

    @settings(
        max_examples=10,
        phases=[Phase.generate],
        database=None,
        deadline=None,
        suppress_health_check=list(HealthCheck),
    )
    @given(contents())
    def collect(root: Item) -> None:
        roots.append(root)

    collect()
    # Hypothesis starts with the smallest content
    return roots[-1]
