"""Area ``nxdl``."""

import re
from functools import lru_cache
from typing import Dict
from typing import Iterator
from typing import Optional
from typing import Pattern
from typing import Tuple
from xml.etree.ElementTree import Element

from ..classes import NXDL
from ..classes import NexusItem
from ..classes import nxdl_files
from .area import Area

AREA = Area()

_KINDS = ("group", "field", "attribute")


@AREA.implements("nxdl.class.file")
@lru_cache(maxsize=None)
def definitions() -> Dict[str, Element]:
    """The root element of each NeXus definition, by its NeXus name."""
    return {root.get("name"): root for root in nxdl_files().values()}


@AREA.implements("nxdl.class.file")
def has_category(class_name: Optional[str], category: str) -> bool:
    definition = definitions().get(class_name)
    return definition is not None and definition.get("category") == category


@AREA.implements("nxdl.class.file")
def extended_definition(definition: Element) -> Optional[Element]:
    return definitions().get(definition.get("extends"))


@AREA.implements("nxdl.class.ignore")
def ignores(class_name: str, what: str) -> bool:
    """``what`` is Declared, ExtraGroups, ExtraFields or ExtraAttributes."""
    return definitions()[class_name].get(f"ignore{what}") in ("true", "1")


@AREA.implements("nxdl.item", "nxdl.group.choice")
def contained_items(element: Element) -> Iterator[NexusItem]:
    """The NeXus items in one XML element."""
    for name, item in _named_elements(element):
        is_link = item.tag == f"{NXDL}link"
        target = _link_targets().get(item) if is_link else item
        kind = _kind(target)
        if kind is not None:
            item_type = target.get("type") if kind == "group" else None
            name_type = _name_type(item, kind, name)
            yield NexusItem(kind, name, item_type, name_type, (target,))


def _named_elements(element: Element) -> Iterator[Tuple[Optional[str], Element]]:
    """The XML elements in ``element`` or in a ``choice`` in it, with their NeXus name."""
    for child in element:
        for item in child if child.tag == f"{NXDL}choice" else [child]:
            yield child.get("name"), item


@AREA.implements("nxdl.item.name-type")
def _name_type(element: Element, kind: str, name: Optional[str]) -> str:
    is_unnamed_group = kind == "group" and not name
    return element.get("nameType", "any" if is_unnamed_group else "specified")


@AREA.implements("nxdl.item.name-type")
@lru_cache(maxsize=None)
def allowed_names(item: NexusItem) -> Pattern[str]:
    """The names that a NeXus item allows."""
    if item.name_type == "any":
        return re.compile(".*", re.DOTALL)
    if item.name_type == "specified":
        return re.compile(re.escape(item.name))
    parts = re.findall("[A-Z]+|[^A-Z]+", item.name)
    pattern = "".join(".*" if part.isupper() else re.escape(part) for part in parts)
    return re.compile(pattern, re.DOTALL)


def _kind(element: Optional[Element]) -> Optional[str]:
    kind = None if element is None else element.tag[len(NXDL) :]
    return kind if kind in _KINDS else None


@lru_cache(maxsize=None)
def _link_targets() -> Dict[Element, Element]:
    """The XML element of the NeXus target of each NeXus link that has one."""
    targets = {}
    for definition in definitions().values():
        for link in definition.iter(f"{NXDL}link"):
            target = _find_target(definition, link.get("target"))
            if target is not None:
                targets[link] = target
    return targets


@AREA.implements("nxdl.link.target")
def _find_target(definition: Element, path: str) -> Optional[Element]:
    """Each step of ``path`` is a name, a type, or ``name:type``."""
    elements = [definition]
    for step in path.strip("/").split("/"):
        elements = [
            item
            for element in elements
            for name, item in _named_elements(element)
            if _kind(item) in ("group", "field")
            and step in (name, item.get("type"), f"{name}:{item.get('type')}")
        ]
    return elements[0] if elements else None
