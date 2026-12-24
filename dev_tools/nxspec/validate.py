"""Validate the content of a data file with the statements of the NeXus Specification.

This module follows all paths. What applies to an item on a path is in ``statements``.
"""

from dataclasses import dataclass
from typing import Any
from typing import FrozenSet
from typing import Iterator
from typing import List
from typing import Set
from typing import Tuple

from .classes import NexusItem
from .content import Item
from .paths import ItemOnPath
from .paths import Path
from .statements import check
from .statements import convention
from .statements import data

_RULES = {**data.AREA.rules, **convention.AREA.rules, **check.AREA.rules}


@dataclass(frozen=True)
class Result:
    """The result for an item on one path.

    The path has a step for each item after the root group. The groups to which an
    attribute ``default`` leads are one step.
    """

    path: Path
    coverage: str
    broken: FrozenSet[str]


def validate_content(root: Item, all_paths: bool = True) -> Iterator[Result]:
    """The results for each item on each path.

    Without ``all_paths``, the items below a group are left out if they already have the
    same results on another path.
    """
    for place in _Paths(all_paths).follow(root):
        broken = check.broken_rules(place, _RULES)
        yield Result(place.path, place.coverage, broken)


class _Paths:
    def __init__(self, all_paths: bool) -> None:
        self._all_paths = all_paths
        # The groups on the present path, or all groups until now without all_paths
        self._passed: Set[Tuple[Any, ...]] = set()

    def follow(self, root: Item) -> Iterator[ItemOnPath]:
        roots = (root, *root.other_roots)
        for item in roots:
            place = ItemOnPath(item, (), None, "described", root_count=len(roots))
            yield place
            yield from self._after_group(place)

    def _after_group(self, group: ItemOnPath) -> Iterator[ItemOnPath]:
        # A group can have a location in itself
        state = (
            id(group.item.content),
            check.comparison_class(group),
            check.ignores_all_below(group),
            group.corresponding,
        )
        if state in self._passed:
            return
        self._passed.add(state)

        places = _next_places(group)
        for place in places:
            yield place
            if place.item.kind == "group":
                yield from self._after_group(place)
            else:
                yield from _below(place)

        # Last, so that without all_paths a result is on a path without ``default``
        for place in places:
            yield from self._after_default(place)

        if self._all_paths:
            self._passed.remove(state)

    def _after_default(self, attribute: ItemOnPath) -> Iterator[ItemOnPath]:
        steps = check.default_path_groups(attribute)
        if not steps:
            return
        path = (*attribute.path, "/".join(step.step for step in steps))
        last = attribute.parent
        for step in steps:
            corresponding = check.corresponding_groups(last, step)
            last = ItemOnPath(step, path, last, "described", (), corresponding)
        yield last
        yield from self._after_group(last)


def _below(place: ItemOnPath) -> Iterator[ItemOnPath]:
    """What a field or an attribute contains, without what is below a group."""
    for child in _next_places(place):
        yield child
        if child.item.kind != "group":
            yield from _below(child)


def _next_places(parent: ItemOnPath) -> List[ItemOnPath]:
    """The items that a group or a field directly contains, and its attributes."""
    candidates = check.candidates(parent)
    return [_next_place(parent, item, candidates) for item in parent.item.content]


def _next_place(
    parent: ItemOnPath, item: Item, candidates: List[NexusItem]
) -> ItemOnPath:
    matching = tuple(c for c in candidates if check.matches(c, item))
    is_group = item.kind == "group"
    return ItemOnPath(
        item,
        (*parent.path, item.step),
        parent,
        check.coverage(parent, item, matching),
        matching,
        check.corresponding_groups(parent, item) if is_group else (),
    )
