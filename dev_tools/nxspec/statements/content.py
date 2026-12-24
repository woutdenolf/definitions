"""Area ``content``."""

import re

from ..paths import ItemOnPath
from .area import Area

AREA = Area()

_NAME = re.compile(r"[a-zA-Z0-9_]([a-zA-Z0-9_.]*[a-zA-Z0-9_])?")
_MAX_NAME_LENGTH = 63


@AREA.rule("content.group.class-presence")
def has_class(place: ItemOnPath) -> bool:
    is_group = place.item.kind == "group" and not place.is_root
    return not is_group or bool(place.item.class_name)


@AREA.rule("content.item.name-presence")
def has_name(place: ItemOnPath) -> bool:
    return place.is_root or place.item.name is not None


@AREA.rule("content.item.name-pattern")
def has_name_that_fits_the_pattern(place: ItemOnPath) -> bool:
    name = place.item.name
    return place.is_root or name is None or _NAME.fullmatch(name) is not None


@AREA.rule("content.item.name-length")
def has_short_name(place: ItemOnPath) -> bool:
    name = place.item.name
    return place.is_root or name is None or len(name) <= _MAX_NAME_LENGTH


@AREA.rule("content.attribute.reserved-prefix")
def has_no_reserved_prefix(place: ItemOnPath) -> bool:
    is_attribute = place.item.kind == "attribute"
    return not (is_attribute and (place.item.name or "").startswith("NX_"))


@AREA.rule("content.item.existence")
def exists(place: ItemOnPath) -> bool:
    return place.item.kind != "missing"


@AREA.rule("content.root.class")
def has_root_class(place: ItemOnPath) -> bool:
    return not place.is_root or place.item.class_name == "NXroot"
