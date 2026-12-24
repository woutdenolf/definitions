"""Area ``language``."""

from dataclasses import replace
from functools import lru_cache
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from xml.etree.ElementTree import Element

from ..classes import NexusItem
from . import nxdl
from .area import Area

AREA = Area()


@AREA.implements("language.class.base")
def is_base_class(name: Optional[str]) -> bool:
    return nxdl.has_category(name, "base")


@AREA.implements("language.class.application")
def is_application_definition(name: Any) -> bool:
    """False if ``name`` is not a string."""
    return isinstance(name, str) and nxdl.has_category(name, "application")


@AREA.implements("language.class.ignore")
def ignores(class_name: str, what: str) -> bool:
    """``what`` is Declared, ExtraGroups, ExtraFields or ExtraAttributes."""
    return nxdl.ignores(class_name, what)


@AREA.implements("language.item.allowed-names")
def allows_name(item: NexusItem, name: str) -> bool:
    return nxdl.allowed_names(item).fullmatch(name) is not None


@AREA.implements("language.class.inheritance")
@lru_cache(maxsize=None)
def class_items(class_name: Optional[str]) -> Tuple[NexusItem, ...]:
    """The NeXus items that belong to a NeXus definition."""
    elements: List[Element] = []
    definition = nxdl.definitions().get(class_name)
    while definition is not None and definition not in elements:
        elements.append(definition)
        definition = nxdl.extended_definition(definition)
    return _merged_items(tuple(elements))


@AREA.implements("language.class.inheritance")
def nexus_items(item: NexusItem) -> Tuple[NexusItem, ...]:
    """The NeXus items that belong to another NeXus item."""
    return _merged_items(item.elements)


@lru_cache(maxsize=None)
def _merged_items(elements: Tuple[Element, ...]) -> Tuple[NexusItem, ...]:
    """The NeXus items in XML elements that are in the same place."""
    found: Dict[Tuple[str, Optional[str], Optional[str]], List[NexusItem]] = {}
    for element in elements:
        for item in nxdl.contained_items(element):
            found.setdefault((item.kind, item.name, item.type), []).append(item)
    # The first one is in the class that extends the others
    return tuple(
        replace(items[0], elements=tuple(e for item in items for e in item.elements))
        for items in found.values()
    )
