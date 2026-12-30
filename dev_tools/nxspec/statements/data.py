"""Area ``data``."""

import re

from ..paths import ItemOnPath
from .area import Area

AREA = Area()

_NAME = re.compile(r"[a-zA-Z0-9_]([a-zA-Z0-9_.]*[a-zA-Z0-9_])?")
_MAX_NAME_LENGTH = 63


@AREA.rule("data.group.class-presence")
def has_class(place: ItemOnPath) -> bool:
    is_group = place.item.kind == "group" and not place.is_root
    return not is_group or bool(place.item.class_name)


@AREA.rule("data.item.name-presence")
def has_name(place: ItemOnPath) -> bool:
    return place.is_root or place.item.name is not None


@AREA.rule("data.item.name-pattern")
def has_name_that_fits_the_pattern(place: ItemOnPath) -> bool:
    name = place.item.name
    return place.is_root or name is None or _NAME.fullmatch(name) is not None


@AREA.rule("data.item.name-length")
def has_short_name(place: ItemOnPath) -> bool:
    name = place.item.name
    return place.is_root or name is None or len(name) <= _MAX_NAME_LENGTH


@AREA.rule("data.item.name-unique")
def has_unique_name(place: ItemOnPath) -> bool:
    return place.is_root or place.item.name is None or _count_name(place) == 1


def _count_name(place: ItemOnPath) -> int:
    """The items of the parent that share their names with this item and have its name."""
    return sum(item.step == place.item.step for item in place.parent.item.content)


@AREA.rule("data.attribute.reserved-prefix")
def has_no_reserved_prefix(place: ItemOnPath) -> bool:
    is_attribute = place.item.kind == "attribute"
    return not (is_attribute and (place.item.name or "").startswith("NX_"))


@AREA.rule("data.item.existence")
def exists(place: ItemOnPath) -> bool:
    return place.item.kind != "missing"


@AREA.rule("data.root.count")
def has_one_root(place: ItemOnPath) -> bool:
    return not place.is_root or place.root_count == 1


@AREA.rule("data.field.items")
def contains_only_attributes(place: ItemOnPath) -> bool:
    is_field = place.item.kind == "field"
    return not is_field or all(c.kind == "attribute" for c in place.item.content)


@AREA.rule("data.attribute.items")
def contains_nothing(place: ItemOnPath) -> bool:
    return place.item.kind != "attribute" or not place.item.content


@AREA.rule("data.root.class")
def has_root_class(place: ItemOnPath) -> bool:
    return not place.is_root or place.item.class_name == "NXroot"
